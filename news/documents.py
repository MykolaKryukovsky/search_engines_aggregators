from django_elasticsearch_dsl import Document, fields
from django_elasticsearch_dsl.registries import registry
from django.db.models import Model
from typing import List

from .models import News


@registry.register_document
class NewsDocument(Document):
    """
    Документ Elasticsearch для індексації, повнотекстового пошуку та фільтрації агрегованих новин.
    """
    source: fields.KeywordField = fields.KeywordField()
    category: fields.KeywordField = fields.KeywordField()

    class Index:
        name: str = 'news_index'
        settings: dict = {'number_of_shards': 1, 'number_of_replicas': 0}

    class Django:
        model: Model = News
        fields: List[str] = ['id', 'title', 'content', 'url', 'published_at']
