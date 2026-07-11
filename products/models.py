from django.db import models
from typing import Dict, Any, Tuple


class Category(models.Model):
    """
    Модель для представлення категорій товарів в інтернет-магазині.
    """
    name: models.CharField = models.CharField(max_length=100, verbose_name="Назва категорії")
    slug: models.SlugField = models.SlugField(unique=True)

    class Meta:
        verbose_name = "Категорія товарів"
        verbose_name_plural = "Категорії товарів"

    def __str__(self) -> str:
        return str(self.name)


class Product(models.Model):
    """
    Модель для представлення конкретного товару з його характеристиками та ціною.
    """
    category: models.ForeignKey = models.ForeignKey(Category, on_delete=models.CASCADE, related_name="products", verbose_name="Категорія")
    name: models.CharField = models.CharField(max_length=255, verbose_name="Назва товару")
    brand: models.CharField = models.CharField(max_length=100, db_index=True, verbose_name="Бренд")
    description: models.TextField = models.TextField(verbose_name="Опис товару")
    price: models.DecimalField = models.DecimalField(max_digits=10, decimal_places=2, db_index=True, verbose_name="Ціна")
    in_stock: models.BooleanField = models.BooleanField(default=True, verbose_name="В наявності")
    attributes: models.JSONField = models.JSONField(default=dict, blank=True, verbose_name="Характеристики (JSON)")
    created_at: models.DateTimeField = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Товар"
        verbose_name_plural = "Товари"

    def __str__(self) -> str:
        return str(self.name)


class AnalyticsRecord(models.Model):
    """
    Модель для збереження числових метрик з метою подальшого аналізу за допомогою Pandas.
    """
    user: models.ForeignKey = models.ForeignKey('users.User', on_delete=models.CASCADE, related_name='analytics_data')
    metric_name: models.CharField = models.CharField(max_length=100, db_index=True, verbose_name="Назва метрики (напр., sales, views)")
    segment: models.CharField = models.CharField(max_length=100, db_index=True, verbose_name="Сегмент / Категорія (напр., B2B, Kyiv)")
    value: models.FloatField = models.FloatField(verbose_name="Числове значення для аналізу")
    timestamp: models.DateTimeField = models.DateTimeField(verbose_name="Час фіксації показника")

    class Meta:
        verbose_name = "Аналітичний запис"
        verbose_name_plural = "Аналітичні записи"

    def __str__(self) -> str:
        return f"{self.metric_name} - {self.segment}: {self.value}"


class UserAction(models.Model):
    """
    Модель для фіксації дій користувача з метою побудови системи рекомендацій товарів.
    """
    ACTION_CHOICES: Tuple[Tuple[str, str], ...] = (
        ('VIEW', 'Перегляд'),
        ('PURCHASE', 'Покупка'),
    )
    user: models.ForeignKey = models.ForeignKey('users.User', on_delete=models.CASCADE, related_name='actions')
    product: models.ForeignKey = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='interactions')
    action_type: models.CharField = models.CharField(max_length=10, choices=ACTION_CHOICES)
    timestamp: models.DateTimeField = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Дія користувача"
        verbose_name_plural = "Дії користувачів"

    def __str__(self) -> str:
        return f"{self.user} - {self.action_type} - {self.product}"
