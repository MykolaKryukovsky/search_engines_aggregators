from django.db import models
from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver
from typing import Dict, Any, Tuple


class Company(models.Model):
    """
    Модель для представлення профілю компанії, якою керує роботодавець.
    """
    employer: models.OneToOneField = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='company_profile',
        verbose_name="Роботодавець"
    )
    name: models.CharField = models.CharField(max_length=255, verbose_name="Назва компанії")
    website: models.URLField = models.URLField(blank=True, null=True, verbose_name="Сайт компанії")
    description: models.TextField = models.TextField(verbose_name="Про компанію")
    logo: models.ImageField = models.ImageField(upload_to='company_logos/', blank=True, null=True, verbose_name="Логотип")
    created_at: models.DateTimeField = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Профіль компанії"
        verbose_name_plural = "Профілі компаній"

    def __str__(self) -> str:
        return str(self.name)


class Vacancy(models.Model):
    """
    Модель для представлення вакансії, що зібрана парсером або створена роботодавцем вручну.
    """
    title: models.CharField = models.CharField(max_length=255, verbose_name="Назва вакансії")
    company: models.CharField = models.CharField(max_length=255, verbose_name="Компанія")
    description: models.TextField = models.TextField(verbose_name="Опис вакансії")
    city: models.CharField = models.CharField(max_length=100, db_index=True, verbose_name="Місто")
    salary_min: models.IntegerField = models.IntegerField(null=True, blank=True, verbose_name="Мінімальна зарплата")
    salary_max: models.IntegerField = models.IntegerField(null=True, blank=True, verbose_name="Максимальна зарплата")
    currency: models.CharField = models.CharField(max_length=10, default="UAH", verbose_name="Валюта")
    url: models.URLField = models.URLField(unique=True, max_length=500, verbose_name="Посилання на сайт")
    source: models.CharField = models.CharField(max_length=100, db_index=True, verbose_name="Джерело (напр., Work.ua)")
    created_at: models.DateTimeField = models.DateTimeField(auto_now_add=True, verbose_name="Дата додавання")
    company_link: models.ForeignKey = models.ForeignKey(
        Company,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='vacancies'
    )

    class Meta:
        verbose_name = "Вакансія"
        verbose_name_plural = "Вакансії"
        ordering = ['-created_at']

    def __str__(self) -> str:
        return f"{self.title} в {self.company}"


class JobApplication(models.Model):
    """
    Модель для фіксації та трекінгу статусів відгуків розробників на доступні вакансії.
    """
    STATUS_CHOICES: Tuple[Tuple[str, str], ...] = (
        ('PENDING', 'На розгляді'),
        ('ACCEPTED', 'Запрошено на співбесіду'),
        ('REJECTED', 'Відхилено'),
    )
    vacancy: models.ForeignKey = models.ForeignKey(Vacancy, on_delete=models.CASCADE, related_name='applications', verbose_name="Вакансія")
    applicant: models.ForeignKey = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='job_applications', verbose_name="Кандидат")
    cover_letter: models.TextField = models.TextField(blank=True, verbose_name="Супровідний лист")
    status: models.CharField = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING', verbose_name="Статус відгуку")
    created_at: models.DateTimeField = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Відгук на вакансію"
        verbose_name_plural = "Відгуки на вакансії"
        unique_together = ('vacancy', 'applicant')

    def __str__(self) -> str:
        return f"Відгук {self.applicant.username} на {self.vacancy.title}"


class Notification(models.Model):
    """
    Модель внутрішньої системи сповіщень користувачів платформи про зміну статусів відгуків.
    """
    user: models.ForeignKey = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notifications',
        verbose_name="Користувач"
    )
    message: models.CharField = models.CharField(max_length=500, verbose_name="Текст сповіщення")
    is_read: models.BooleanField = models.BooleanField(default=False, verbose_name="Прочитано")
    created_at: models.DateTimeField = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Сповіщення"
        verbose_name_plural = "Сповіщення"
        ordering = ['-created_at']

    def __str__(self) -> str:
        return f"Сповіщення для {self.user.username}: {self.message[:30]}"


@receiver(post_save, sender=JobApplication)
def create_application_notification(sender: Any, instance: JobApplication, created: bool, **kwargs: Any) -> None:
    if not created:
        status_mapping: Dict[str, str] = {
            'ACCEPTED': '🎉 Вітаємо! Вас запрошено на співбесіду на вакансію',
            'REJECTED': '😔 На жаль, ваш відгук було відхилено компанією на вакансію',
        }
        if instance.status in status_mapping:
            msg_text: str = f"{status_mapping[instance.status]} '{instance.vacancy.title}'."
            Notification.objects.create(
                user=instance.applicant,
                message=msg_text
            )
