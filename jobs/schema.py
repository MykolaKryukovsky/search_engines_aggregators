import graphene
from graphene_django import DjangoObjectType
from django.core.exceptions import PermissionDenied
from django.utils import timezone
from typing import Any, List, Optional
from .models import Vacancy, Company, JobApplication, Notification
from .documents import VacancyDocument


class NotificationType(DjangoObjectType):
    class Meta:
        model = Notification
        fields = "__all__"


class VacancyType(DjangoObjectType):
    class Meta:
        model = Vacancy
        fields = "__all__"


class VacancyConnection(graphene.ObjectType):
    items: graphene.List = graphene.List(VacancyType)
    total: graphene.Int = graphene.Int()


class VacancyFilterInput(graphene.InputObjectType):
    city: graphene.String = graphene.String()
    source: graphene.String = graphene.String()
    min_salary: graphene.Int = graphene.Int()


class CompanyType(DjangoObjectType):
    class Meta:
        model = Company
        fields = "__all__"


class JobApplicationType(DjangoObjectType):
    class Meta:
        model = JobApplication
        fields = "__all__"


class CreateVacancyMutation(graphene.Mutation):
    """
    Мутація для створення нової вакансії роботодавцем.
    """
    class Arguments:
        title = graphene.String(required=True)
        description = graphene.String(required=True)
        city = graphene.String(required=True)
        salary_min = graphene.Int()
        salary_max = graphene.Int()

    vacancy = graphene.Field(VacancyType)

    def mutate(
        self,
        info: Any,
        title: str,
        description: str,
        city: str,
        salary_min: Optional[int] = None,
        salary_max: Optional[int] = None
    ) -> "CreateVacancyMutation":
        user = info.context.user
        if user.is_anonymous or user.role != 'EMPLOYER':
            raise PermissionDenied("Тільки роботодавці можуть створювати вакансії!")
        company_profile, _ = Company.objects.get_or_create(
            employer=user,
            defaults={"name": f"Компанія {user.username}", "description": "Опис відсутній"}
        )
        vacancy = Vacancy.objects.create(
            title=title,
            company=company_profile.name,
            company_link=company_profile,
            description=description,
            city=city,
            salary_min=salary_min,
            salary_max=salary_max,
            source="Внутрішня вакансія платформи",
            url=f"https://devhub.local{user.id}-{timezone.now().timestamp()}"
        )
        return CreateVacancyMutation(vacancy=vacancy)


class ApplyToJobMutation(graphene.Mutation):
    """
    Мутація для надсилання відгуку розробника на вакансію.
    """
    class Arguments:
        vacancy_id = graphene.Int(required=True)
        cover_letter = graphene.String()

    application = graphene.Field(JobApplicationType)

    def mutate(
        self,
        info: Any,
        vacancy_id: int,
        cover_letter: str = ""
    ) -> "ApplyToJobMutation":
        user = info.context.user
        if user.is_anonymous or user.role != 'DEVELOPER':
            raise PermissionDenied("Тільки розробники можуть відгукуватися на вакансії!")
        vacancy = Vacancy.objects.get(id=vacancy_id)
        application = JobApplication.objects.create(
            vacancy=vacancy,
            applicant=user,
            cover_letter=cover_letter
        )
        return ApplyToJobMutation(application=application)


class Mutation(graphene.ObjectType):
    create_vacancy: graphene.Field = CreateVacancyMutation.Field()
    apply_to_job: graphene.Field = ApplyToJobMutation.Field()


class Query(graphene.ObjectType):
    """
    Клас запитів для пошуку вакансій через Elasticsearch та перегляду відгуків і сповіщень.
    """
    search_jobs: graphene.Field = graphene.Field(
        VacancyConnection,
        query=graphene.String(),
        filter=graphene.Argument(VacancyFilterInput),
        page=graphene.Int(default_value=1),
        limit=graphene.Int(default_value=10)
    )
    my_notifications: graphene.List = graphene.List(NotificationType)
    my_company_applications: graphene.List = graphene.List(JobApplicationType)
    my_sent_applications: graphene.List = graphene.List(JobApplicationType)

    def resolve_search_jobs(
        self,
        info: Any,
        query: Optional[str] = None,
        filter: Optional[VacancyFilterInput] = None,
        page: int = 1,
        limit: int = 10
    ) -> VacancyConnection:
        search = VacancyDocument.search()
        if query:
            search = search.query("multi_match", query=query, fields=["title^3", "company^2", "description"], fuzziness="AUTO")
        else:
            search = search.query("match_all")
        if filter:
            if filter.city:
                search = search.filter("term", city=filter.city)
            if filter.source:
                search = search.filter("term", source=filter.source)
            if filter.min_salary:
                search = search.filter("range", salary_max={"gte": filter.min_salary})
        if not query:
            search = search.sort("-created_at")
        start = (page - 1) * limit
        end = start + limit
        response = search[start:end].execute()
        hit_ids = [hit.meta.id for hit in response]
        db_models = Vacancy.objects.in_bulk(hit_ids)
        ordered_items = [db_models[int(hid)] for hid in hit_ids if int(hid) in db_models]
        return VacancyConnection(items=ordered_items, total=response.hits.total.value)

    def resolve_my_notifications(self, info: Any) -> List[Notification]:
        user = info.context.user
        if user.is_anonymous:
            return []
        return list(Notification.objects.filter(user=user))

    def resolve_my_company_applications(self, info: Any) -> List[JobApplication]:
        user = info.context.user
        if user.is_anonymous or user.role != 'EMPLOYER':
            return []
        return list(JobApplication.objects.filter(vacancy__company_link__employer=user))

    def resolve_my_sent_applications(self, info: Any) -> List[JobApplication]:
        user = info.context.user
        if user.is_anonymous:
            return []
        return list(JobApplication.objects.filter(applicant=user))
