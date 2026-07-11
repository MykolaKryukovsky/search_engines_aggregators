from django_elasticsearch_dsl import Document, fields
from django_elasticsearch_dsl.registries import registry
from django.db.models import Model
from typing import List

from .models import User, Project, Question, PostImage


@registry.register_document
class UserDocument(Document):
    """
    Документ Elasticsearch для індексації, повнотекстового пошуку та фільтрації профілів користувачів.
    """
    username: fields.TextField = fields.TextField(attr='username')
    role: fields.KeywordField = fields.KeywordField(attr='role')
    bio: fields.TextField = fields.TextField(attr='bio')

    class Index:
        name: str = 'users_index'

    class Django:
        model: Model = User


@registry.register_document
class ProjectDocument(Document):
    """
    Документ Elasticsearch для повнотекстового пошуку проектів розробників з урахуванням морфології.
    """
    title: fields.TextField = fields.TextField(analyzer='ukrainian')
    description: fields.TextField = fields.TextField(analyzer='ukrainian')
    tech_stack: fields.TextField = fields.TextField()

    class Index:
        name: str = 'projects_index'

    class Django:
        model: Model = Project


@registry.register_document
class QuestionDocument(Document):
    """
    Документ Elasticsearch для пошуку технічних питань спільноти за текстом та тегами.
    """
    title: fields.TextField = fields.TextField(analyzer='ukrainian')
    body: fields.TextField = fields.TextField(analyzer='ukrainian')
    tags: fields.KeywordField = fields.KeywordField()

    class Index:
        name: str = 'questions_index'

    class Django:
        model: Model = Question


@registry.register_document
class PostImageDocument(Document):
    """
    Документ Elasticsearch для пошуку публікацій фотохостингу за підписами, тегами та метаданими камер.
    """
    caption: fields.TextField = fields.TextField(analyzer='ukrainian')
    tags: fields.KeywordField = fields.KeywordField()
    camera_model: fields.KeywordField = fields.KeywordField()

    class Index:
        name: str = 'photos_index'

    class Django:
        model: Model = PostImage
        fields: List[str] = ['id', 'created_at']
