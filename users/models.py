from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.exceptions import ValidationError
from typing import Tuple


class User(AbstractUser):
    """
    Кастомна модель користувача з розширеними полями для соцмережі розробників.
    """
    ROLE_CHOICES: Tuple[Tuple[str, str], ...] = (
        ('DEVELOPER', 'Developer'),
        ('EMPLOYER', 'Employer'),
    )

    email: models.EmailField = models.EmailField(unique=True, blank=False)
    role: models.CharField = models.CharField(max_length=20, choices=ROLE_CHOICES, default='DEVELOPER')
    bio: models.TextField = models.TextField(max_length=500, blank=True)
    github_username: models.CharField = models.CharField(max_length=100, blank=True)
    avatar: models.ImageField = models.ImageField(upload_to='avatars/', blank=True, null=True)
    karma: models.PositiveIntegerField = models.PositiveIntegerField(default=0)

    REQUIRED_FIELDS: list[str] = ['email', 'role']

    def __str__(self) -> str:
        return f"{self.username} ({self.role})"

    def clean(self) -> None:
        super().clean()
        if self.role not in dict(self.ROLE_CHOICES):
            raise ValidationError({'role': 'Недопустимая роль пользователя.'})


class Project(models.Model):
    """
    Модель для представлення портфоліо проектів, якими діляться розробники.
    """
    user: models.ForeignKey = models.ForeignKey(User, on_delete=models.CASCADE, related_name='projects')
    title: models.CharField = models.CharField(max_length=255, verbose_name="Назва проекту")
    description: models.TextField = models.TextField(verbose_name="Опис проекту")
    tech_stack: models.CharField = models.CharField(max_length=500, verbose_name="Технологічний стек (через кому)")
    github_url: models.URLField = models.URLField(blank=True, null=True)
    created_at: models.DateTimeField = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return str(self.title)


class Question(models.Model):
    """
    Модель для представлення технічних запитань усередині спільноти платформи.
    """
    user: models.ForeignKey = models.ForeignKey(User, on_delete=models.CASCADE, related_name='questions')
    title: models.CharField = models.CharField(max_length=255, verbose_name="Запитання")
    body: models.TextField = models.TextField(verbose_name="Детальний опис проблеми")
    tags: models.CharField = models.CharField(max_length=255, verbose_name="Теги (через кому)")
    created_at: models.DateTimeField = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return str(self.title)


class PostImage(models.Model):
    """
    Модель публікації фотохостингу для обміну зображеннями та пошуку за метаданими.
    """
    user: models.ForeignKey = models.ForeignKey(User, on_delete=models.CASCADE, related_name='photos')
    image: models.ImageField = models.ImageField(upload_to='posts/', verbose_name="Фотографія")
    caption: models.TextField = models.TextField(blank=True, verbose_name="Опис / Підпис")
    tags: models.CharField = models.CharField(max_length=255, db_index=True, verbose_name="Теги (через кому, напр: закат, travel)")
    camera_model: models.CharField = models.CharField(max_length=100, blank=True, verbose_name="Метадані: Камера")
    created_at: models.DateTimeField = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"Фото від {self.user.username} - {self.created_at.strftime('%Y-%m-%d')}"
