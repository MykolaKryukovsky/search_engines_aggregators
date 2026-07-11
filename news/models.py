from django.db import models


class News(models.Model):
    """
    Модель для збереження агрегованих новин з різних зовнішніх джерел контенту.
    """
    title: models.CharField = models.CharField(max_length=255, verbose_name="Заголовок")
    content: models.TextField = models.TextField(verbose_name="Текст новини")
    url: models.URLField = models.URLField(unique=True, max_length=500, verbose_name="Посилання на першоджерело")
    source: models.CharField = models.CharField(max_length=100, db_index=True, verbose_name="Джерело (напр., ТСН, УП)")
    category: models.CharField = models.CharField(max_length=100, db_index=True, verbose_name="Категорія (напр., Політика, Спорт)")
    published_at: models.DateTimeField = models.DateTimeField(db_index=True, verbose_name="Дата та час публікації")
    created_at: models.DateTimeField = models.DateTimeField(auto_now_add=True, verbose_name="Дата додавання в систему")

    class Meta:
        verbose_name = "Новина"
        verbose_name_plural = "Новини"
        ordering = ['-published_at']

    def __str__(self) -> str:
        return str(self.title)
