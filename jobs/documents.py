from django_elasticsearch_dsl import Document, fields
from django_elasticsearch_dsl.registries import registry
from django.db.models import Model
from typing import List
from .models import Vacancy


@registry.register_document
class VacancyDocument(Document):
    """
    Документ Elasticsearch для індексації, повнотекстового пошуку та багатокритеріальної фільтрації вакансій.
    """
    city: fields.KeywordField = fields.KeywordField()
    source: fields.KeywordField = fields.KeywordField()
    salary_min: fields.IntegerField = fields.IntegerField()
    salary_max: fields.IntegerField = fields.IntegerField()

    class Index:
        name: str = 'jobs_index'
        settings: dict = {'number_of_shards': 1, 'number_of_replicas': 0}

    class Django:
        model: Model = Vacancy
        fields: List[str] = ['id', 'title', 'company', 'description', 'currency', 'url', 'created_at']
