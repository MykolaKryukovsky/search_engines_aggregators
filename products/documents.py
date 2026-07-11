from django_elasticsearch_dsl import Document, fields
from django_elasticsearch_dsl.registries import registry
from django.db.models import Model
from typing import Any, List, Union
from .models import Product, Category, AnalyticsRecord


@registry.register_document
class ProductDocument(Document):
    """
    Документ Elasticsearch для індексації та повнотекстового пошуку товарів.
    """
    brand: fields.KeywordField = fields.KeywordField()
    price: fields.FloatField = fields.FloatField()
    in_stock: fields.BooleanField = fields.BooleanField()
    category: fields.ObjectField = fields.ObjectField(properties={
        'id': fields.IntegerField(),
        'name': fields.KeywordField(),
    })
    attributes: fields.ObjectField = fields.ObjectField()

    class Index:
        name: str = 'products_index'
        settings: dict = {'number_of_shards': 1, 'number_of_replicas': 0}

    class Django:
        model: Model = Product
        fields: List[str] = ['id', 'name', 'description', 'created_at']
        related_models: List[Model] = [Category]

    def get_instances_from_related(self, related_model: Model) -> Any:
        if isinstance(related_model, Category):
            return related_model.products.all()


@registry.register_document
class AnalyticsRecordDocument(Document):
    """
    Документ Elasticsearch для збереження та швидкої агрегації аналітичних метрик.
    """
    metric_name: fields.KeywordField = fields.KeywordField(attr='metric_name')
    segment: fields.KeywordField = fields.KeywordField(attr='segment')
    value: fields.DoubleField = fields.DoubleField(attr='value')
    timestamp: fields.DateField = fields.DateField(attr='timestamp')

    class Index:
        name: str = 'analytics_index'
        settings: dict = {'number_of_shards': 1, 'number_of_replicas': 0}

    class Django:
        model: Model = AnalyticsRecord
