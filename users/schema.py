import graphene
from graphene_django import DjangoObjectType
from django.contrib.auth import get_user_model
import graphql_jwt
from typing import Any, List, Optional

from .models import User, Project, Question, PostImage
from .documents import ProjectDocument, QuestionDocument, PostImageDocument


UserModel = get_user_model()


class ProjectType(DjangoObjectType):
    class Meta:
        model = Project
        fields = "__all__"


class QuestionType(DjangoObjectType):
    class Meta:
        model = Question
        fields = "__all__"


class UserType(DjangoObjectType):
    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'role', 'bio', 'github_username', 'karma')


class RegisterMutation(graphene.Mutation):
    """
    Мутація для реєстрації нового користувача в системі з перевіркою ролей та унікальності даних.
    """
    class Arguments:
        username = graphene.String(required=True)
        password = graphene.String(required=True)
        email = graphene.String(required=True)
        role = graphene.String(default_value="DEVELOPER")

    user = graphene.Field(UserType)

    def mutate(self, info: Any, username: str, password: str, email: str, role: str) -> "RegisterMutation":
        role = role.upper()
        if role not in ['DEVELOPER', 'EMPLOYER']:
            raise Exception("Invalid role. Choose DEVELOPER or EMPLOYER")
        if UserModel.objects.filter(username=username).exists():
            raise Exception("Username already exists")
        if UserModel.objects.filter(email=email).exists():
            raise Exception("Email already exists")
        user = UserModel.objects.create_user(
            username=username,
            email=email,
            password=password,
            role=role
        )
        return RegisterMutation(user=user)

    def mutate(self, info: Any, username: str, password: str, email: str, role: str) -> "RegisterMutation":
        role = role.upper()
        if role not in ['DEVELOPER', 'EMPLOYER']:
            raise Exception("Invalid role. Choose DEVELOPER or EMPLOYER")
        if UserModel.objects.filter(username=username).exists():
            raise Exception("Username already exists")
        if UserModel.objects.filter(email=email).exists():
            raise Exception("Email already exists")
        user = UserModel.objects.create_user(
            username=username,
            email=email,
            password=password,
            role=role
        )
        return RegisterMutation(user=user)


class Mutation(graphene.ObjectType):
    """
    Клас мутацій для управління обліковими записами та JWT-токенами користувачів.
    """
    register: graphene.Field = RegisterMutation.Field()
    token_auth: graphene.Field = graphql_jwt.ObtainJSONWebToken.Field()
    verify_token: graphene.Field = graphql_jwt.Verify.Field()
    refresh_token: graphene.Field = graphql_jwt.Refresh.Field()


class PostImageType(DjangoObjectType):
    image_url: graphene.String = graphene.String()

    class Meta:
        model = PostImage
        fields = "__all__"

    def resolve_image_url(self, info: Any) -> str:
        if self.image:
            return str(info.context.build_absolute_uri(self.image.url))
        return ""


class Query(graphene.ObjectType):
    """
    Клас запитів для роботи з профілями користувачів, пошуком проектів, питань та фотографій.
    """
    me: graphene.Field = graphene.Field(UserType)
    all_users: graphene.List = graphene.List(UserType)
    search_projects: graphene.List = graphene.List(ProjectType, query=graphene.String(required=True))
    search_questions: graphene.List = graphene.List(QuestionType, query=graphene.String(required=True))
    search_photos: graphene.List = graphene.List(
        PostImageType,
        query=graphene.String(),
        tag=graphene.String(),
        camera=graphene.String()
    )

    def resolve_all_users(self, info: Any) -> List[Any]:
        user = info.context.user
        if user.is_anonymous:
            raise Exception('Authentication required to view all users')
        return list(UserModel.objects.all())

    def resolve_me(self, info: Any) -> Optional[Any]:
        user = info.context.user
        if user.is_anonymous:
            return None
        return user

    def resolve_search_projects(self, info: Any, query: str) -> List[Project]:
        s = ProjectDocument.search().query("multi_match", query=query, fields=["title^3", "description", "tech_stack"])
        fps = s.execute()
        p_ids = [hit.meta.id for hit in fps]
        return list(Project.objects.filter(id__in=p_ids))

    def resolve_search_questions(self, info: Any, query: str) -> List[Question]:
        s = QuestionDocument.search().query("multi_match", query=query, fields=["title^4", "body"])
        fqs = s.execute()
        q_ids = [hit.meta.id for hit in fqs]
        return list(Question.objects.filter(id__in=q_ids))

    def resolve_search_photos(
        self,
        info: Any,
        query: Optional[str] = None,
        tag: Optional[str] = None,
        camera: Optional[str] = None
    ) -> List[PostImage]:
        s = PostImageDocument.search()
        if query:
            s = s.query("match", caption=query)
        if tag:
            s = s.filter("term", tags=tag)
        if camera:
            s = s.filter("term", camera_model=camera)
        res = s.execute()
        img_ids = [hit.meta.id for hit in res]
        return list(PostImage.objects.filter(id__in=img_ids))
