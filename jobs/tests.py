import pytest
from typing import Any
from django.contrib.auth import get_user_model
from graphene.test import Client

from .models import Vacancy, Company, JobApplication, Notification


User = get_user_model()


@pytest.mark.django_db
def test_job_application_and_notification_signal() -> None:
    """
    Тест логіки відгуку на вакансію та автоматичного спрацьовування сигналу сповіщень.
    """
    employer = User.objects.create_user(username="employer_corp", email="corp@test.com", role="EMPLOYER")
    developer = User.objects.create_user(username="junior_dev", email="dev@test.com", role="DEVELOPER")

    company = Company.objects.create(employer=employer, name="TechCorp", description="Cool startup")

    vacancy = Vacancy.objects.create(
        title="Python Engineer",
        company=company.name,
        company_link=company,
        description="Write beautiful clean code",
        city="Kyiv",
        url="https://test.com"
    )

    application = JobApplication.objects.create(
        vacancy=vacancy,
        applicant=developer,
        cover_letter="I love Django"
    )
    assert application.status == "PENDING"
    assert Notification.objects.filter(user=developer).count() == 0

    application.status = "ACCEPTED"
    application.save()

    assert Notification.objects.filter(user=developer).count() == 1
    latest_notification = Notification.objects.filter(user=developer).first()
    assert "запрошено на співбесіду" in latest_notification.message
