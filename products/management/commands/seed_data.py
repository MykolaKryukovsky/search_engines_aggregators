import random
from typing import Any, List
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone
from news.models import News
from jobs.models import Vacancy, Company
from products.models import Category, Product, AnalyticsRecord, UserAction
from users.models import Project, Question, PostImage
from news.documents import NewsDocument
from jobs.documents import VacancyDocument
from products.documents import ProductDocument, AnalyticsRecordDocument
from users.documents import UserDocument, ProjectDocument, QuestionDocument, PostImageDocument


User = get_user_model()


class Command(BaseCommand):
    """
    Команда управління Django для комплексного наповнення бази даних тестовим контентом.
    """
    help: str = "Заповнює базу даних та індекси Elasticsearch реалістичними тестовими даними."

    def handle(self, *args: Any, **options: Any) -> None:
        self.stdout.write(self.style.WARNING("Початок генерації даних для 7 модулів..."))

        User.objects.all().exclude(is_superuser=True).delete()
        News.objects.all().delete()
        Vacancy.objects.all().delete()
        Company.objects.all().delete()
        Category.objects.all().delete()
        Product.objects.all().delete()
        AnalyticsRecord.objects.all().delete()
        UserAction.objects.all().delete()

        devs: List[User] = []
        for i in range(1, 6):
            user = User.objects.create_user(
                username=f"developer_{i}",
                email=f"dev_{i}@devhub.local",
                password="securepass123",
                role="DEVELOPER",
                bio=f"Senior Fullstack Developer. Стек: Python, Django, React, Elasticsearch.",
                github_username=f"dev_git_{i}",
                karma=random.randint(10, 200)
            )
            devs.append(user)
            UserDocument().update(user)

        employers: List[User] = []
        for i in range(1, 3):
            user = User.objects.create_user(
                username=f"employer_{i}",
                email=f"hr_{i}@company.local",
                password="securepass123",
                role="EMPLOYER"
            )
            employers.append(user)
            UserDocument().update(user)

        for i, dev in enumerate(devs):
            proj = Project.objects.create(
                user=dev,
                title=f"Платформа агрегації даних v{i}",
                description="Високонавантажений сервіс з інтеграцією Elasticsearch для миттєвого пошуку контенту.",
                tech_stack="Python, Django, GraphQL, React",
                github_url=f"https://github.com{dev.username}/aggregator"
            )
            ProjectDocument().update(proj)

            q = Question.objects.create(
                user=dev,
                title="Як оптимізувати More Like This запити в Elasticsearch 8?",
                body="Потребую допомоги з налаштуванням min_term_freq для великого об'єму текстових даних у JSONField.",
                tags="elasticsearch,django,python"
            )
            QuestionDocument().update(q)

            img = PostImage.objects.create(
                user=dev,
                caption="Робоче місце розробника на сьогодні. Пишемо аналітику на Pandas!",
                tags="workspace,coding,python",
                camera_model="Sony Alpha 7"
            )
            PostImageDocument().update(img)

        categories_news: List[str] = ["TECH", "BUSINESS", "SCIENCE", "HEALTH"]
        sources_news: List[str] = ["ТСН", "Українська Правда", "Dev.ua", "DOU"]
        for i in range(1, 11):
            news = News.objects.create(
                title=f"Революційне оновлення штучного інтелекту в Україні №{i}",
                content="Вітчизняні розробники інтегрували мовні моделі для автоматизації аналізу Big Data в e-commerce.",
                url=f"https://dev.ua{i}",
                source=random.choice(sources_news),
                category=random.choice(categories_news),
                published_at=timezone.now()
            )
            NewsDocument().update(news)

        cities: List[str] = ["Kyiv", "Lviv", "Odesa", "Kharkiv"]
        for i, emp in enumerate(employers):
            comp = Company.objects.create(
                employer=emp,
                name=f"Global IT Solutions {i+1}",
                description="Провідна продуктова компанія.",
                website="https://globalsolutions.local"
            )
            for j in range(1, 4):
                vac = Vacancy.objects.create(
                    title="Senior Python Django Engineer",
                    company=comp.name,
                    company_link=comp,
                    description="Шукаємо спеціаліста для розробки GraphQL API та архітектури баз даних.",
                    city=random.choice(cities),
                    salary_min=4000,
                    salary_max=6000,
                    currency="USD",
                    url=f"https://globalsolutions.local{i}-{j}",
                    source="Внутрішня вакансія"
                )
                VacancyDocument().update(vac)

        cat_shop1 = Category.objects.create(name="Електроніка", slug="electronics")
        cat_shop2 = Category.objects.create(name="Мерч платформи", slug="merch")

        p1 = Product.objects.create(
            category=cat_shop1,
            name="iPhone 15 Pro Max 256GB",
            brand="Apple",
            description="Флагманський смартфон із титановим корпусом та потужним процесором.",
            price=48999.00,
            in_stock=True,
            attributes={"Color": "Titanium Black", "RAM": "8GB", "Storage": "256GB"}
        )
        ProductDocument().update(p1)

        p2 = Product.objects.create(
            category=cat_shop2,
            name="Худі розробника DevHub",
            brand="DevHub",
            description="Тепле оверсайз худі з фірмовим принтом для комфортного кодингу.",
            price=1500.00,
            in_stock=True,
            attributes={"Size": "L", "Material": "Cotton 100%", "Color": "Black"}
        )
        ProductDocument().update(p2)

        segments: List[str] = ["Kyiv", "Lviv", "Odesa"]
        for seg in segments:
            for _ in range(5):
                rec = AnalyticsRecord.objects.create(
                    user=devs[0],
                    metric_name="sales",
                    segment=seg,
                    value=float(random.randint(10000, 50000)),
                    timestamp=timezone.now()
                )
                AnalyticsRecordDocument().update(rec)

        for dev in devs:
            UserAction.objects.create(user=dev, product=p1, action_type="VIEW")
            UserAction.objects.create(user=dev, product=p2, action_type="PURCHASE")

        self.stdout.write(self.style.SUCCESS("🎉 Базу даних та індекси Elasticsearch успішно наповнено!"))
