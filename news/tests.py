import pytest
from typing import Any
from django.utils import timezone
from graphene.test import Client

from .models import News
from .documents import NewsDocument


@pytest.mark.django_db
def test_news_search_and_indexing(graphql_client: Client) -> None:
    """
    Тест інтеграції бази даних, індексації Elasticsearch та GraphQL API пошуку новин.
    """
    news_item = News.objects.create(
        title="Штучний інтелект підкорює світ",
        content="Компанія OpenAI випустила нову революційну модель штучного інтелекту.",
        url="https://test.com",
        source="ТСН",
        category="TECH",
        published_at=timezone.now()
    )

    NewsDocument().update(news_item)

    query = """
        query {
            searchNews(query: "штучний") {
                items {
                    title
                    source
                }
                total
            }
        }
    """
    result = graphql_client.execute(query)
    assert "errors" not in result
    assert result["data"]["searchNews"]["total"] == 1
    assert result["data"]["searchNews"]["items"][0]["title"] == "Штучний інтелект підкорює світ"
