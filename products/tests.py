import pytest
from typing import Any
from django.contrib.auth import get_user_model
from graphene.test import Client

from .models import Category, Product, AnalyticsRecord, UserAction
from .documents import AnalyticsRecordDocument


User = get_user_model()


@pytest.mark.django_db
def test_pandas_analytics_query(graphql_client: Client) -> None:
    """
    Тест аналітичного запиту, який використовує групування Pandas на основі даних Elasticsearch.
    """
    user = User.objects.create_user(username="analyst", email="a@test.com")

    rec1 = AnalyticsRecord.objects.create(user=user, metric_name="sales", segment="Kyiv", value=100.0,
                                          timestamp="2026-01-01T00:00:00Z")
    rec2 = AnalyticsRecord.objects.create(user=user, metric_name="sales", segment="Kyiv", value=200.0,
                                          timestamp="2026-01-02T00:00:00Z")

    AnalyticsRecordDocument().update(rec1)
    AnalyticsRecordDocument().update(rec2)

    query = """
        query {
            analyzeMetric(metricName: "sales") {
                segment
                count
                sumValue
                avgValue
            }
        }
    """
    result = graphql_client.execute(query)
    assert "errors" not in result
    analytics_data = result["data"]["analyzeMetric"][0]
    assert analytics_data["segment"] == "Kyiv"
    assert analytics_data["count"] == 2
    assert analytics_data["sumValue"] == 300.0
    assert analytics_data["avgValue"] == 150.0


@pytest.mark.django_db
def test_recommendations_query_structure(graphql_client: Client) -> None:
    """
    Тест структури відповіді GraphQL API для системи розумних рекомендацій.
    """
    query = """
        query {
            getRecommendations(productId: 1) {
                personalRecs {
                    id
                }
                frequentlyBoughtTogether {
                    id
                }
            }
        }
    """
    result = graphql_client.execute(query)
    assert "errors" not in result
    assert "personalRecs" in result["data"]["getRecommendations"]
    assert "frequentlyBoughtTogether" in result["data"]["getRecommendations"]
