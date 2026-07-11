import pytest
from typing import Any, Generator
from graphene.test import Client
from config.schema import schema
from django_elasticsearch_dsl.registries import registry


@pytest.fixture(scope="session", autouse=True)
def configure_elasticsearch() -> Generator[None, None, None]:
    """
    Сесійна фікстура для ініціалізації та повного очищення індексів Elasticsearch перед тестами.
    """
    for doc in registry.get_documents():
        if doc._index.exists():
            doc._index.delete()
        doc._index.create()
    yield
    for doc in registry.get_documents():
        if doc._index.exists():
            doc._index.delete()

@pytest.fixture
def graphql_client() -> Client:
    """
    Фікстура для надання тестового GraphQL клієнта.
    """
    return Client(schema)
