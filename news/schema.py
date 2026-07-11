import graphene
from graphene_django import DjangoObjectType
from typing import Any, Optional
from .models import News
from .documents import NewsDocument


class NewsType(DjangoObjectType):
    class Meta:
        model = News
        fields = ("id", "title", "content", "url", "source", "category", "published_at")


class NewsConnection(graphene.ObjectType):
    items: graphene.List = graphene.List(NewsType)
    total: graphene.Int = graphene.Int()


class NewsFilterInput(graphene.InputObjectType):
    source: graphene.String = graphene.String()
    category: graphene.String = graphene.String()


class Query(graphene.ObjectType):
    """
    Клас запитів для повнотекстового пошуку та фільтрації агрегованих новин через Elasticsearch.
    """
    search_news: graphene.Field = graphene.Field(
        NewsConnection,
        query=graphene.String(),
        filter=graphene.Argument(NewsFilterInput),
        page=graphene.Int(default_value=1),
        limit=graphene.Int(default_value=10)
    )

    def resolve_search_news(
        self,
        info: Any,
        query: Optional[str] = None,
        filter: Optional[NewsFilterInput] = None,
        page: int = 1,
        limit: int = 10
    ) -> NewsConnection:
        search = NewsDocument.search()
        if query:
            search = search.query("multi_match", query=query, fields=["title^3", "content"], fuzziness="AUTO")
        else:
            search = search.query("match_all")
        if filter:
            if filter.source:
                search = search.filter("term", source=filter.source)
            if filter.category:
                search = search.filter("term", category=filter.category)
        if not query:
            search = search.sort("-published_at")
        start = (page - 1) * limit
        end = start + limit
        response = search[start:end].execute()
        hit_ids = [hit.meta.id for hit in response]
        db_models = News.objects.in_bulk(hit_ids)
        ordered_items = [db_models[int(hid)] for hid in hit_ids if int(hid) in db_models]

        return NewsConnection(
            items=ordered_items,
            total=response.hits.total.value
        )
