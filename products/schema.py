import graphene
from graphene_django import DjangoObjectType
from graphene.types.generic import GenericScalar
from typing import Any, List, Optional
import pandas as pd
from .models import Product, Category, AnalyticsRecord, UserAction
from .documents import ProductDocument, AnalyticsRecordDocument


class CategoryType(DjangoObjectType):
    class Meta:
        model = Category
        fields = "__all__"


class ProductType(DjangoObjectType):
    attributes: GenericScalar = GenericScalar()

    class Meta:
        model = Product
        fields = "__all__"


class ProductConnection(graphene.ObjectType):
    items: graphene.List = graphene.List(ProductType)
    total: graphene.Int = graphene.Int()


class ProductFilterInput(graphene.InputObjectType):
    brand: graphene.String = graphene.String()
    category_id: graphene.Int = graphene.Int()
    max_price: graphene.Float = graphene.Float()


class MetricSummaryType(graphene.ObjectType):
    segment: graphene.String = graphene.String()
    count: graphene.Int = graphene.Int()
    sum_value: graphene.Float = graphene.Float()
    avg_value: graphene.Float = graphene.Float()


class RecommendationsType(graphene.ObjectType):
    personal_recs: graphene.List = graphene.List(ProductType)
    frequently_bought_together: graphene.List = graphene.List(
        ProductType,
        product_id=graphene.Int()
    )


class Query(graphene.ObjectType):
    """
    Клас запитів для пошуку товарів та отримання категорій у каталозі інтернет-магазину.
    """
    search_products: graphene.Field = graphene.Field(
        ProductConnection,
        query=graphene.String(),
        filter=graphene.Argument(ProductFilterInput),
        page=graphene.Int(default_value=1),
        limit=graphene.Int(default_value=10)
    )
    all_categories: graphene.List = graphene.List(CategoryType)

    def resolve_all_categories(self, info: Any) -> Any:
        return Category.objects.all()

    def resolve_search_products(
        self,
        info: Any,
        query: Optional[str] = None,
        filter: Optional[Any] = None,
        page: int = 1,
        limit: int = 10
    ) -> ProductConnection:
        search = ProductDocument.search()
        if query:
            search = search.query("multi_match", query=query, fields=["name^4", "description"])
        else:
            search = search.query("match_all")
        if filter:
            if filter.brand:
                search = search.filter("term", brand=filter.brand)
            if filter.category_id:
                search = search.filter("term", **{"category.id": filter.category_id})
            if filter.max_price:
                search = search.filter("range", price={"lte": filter.max_price})
        start = (page - 1) * limit
        end = start + limit
        response = search[start:end].execute()
        hit_ids = [hit.meta.id for hit in response]
        db_models = Product.objects.in_bulk(hit_ids)
        ordered_items = [db_models[int(hid)] for hid in hit_ids if int(hid) in db_models]
        return ProductConnection(items=ordered_items, total=response.hits.total.value)


class AnalyticsQuery(graphene.ObjectType):
    """
    Клас аналітичних запитів для статистичної агрегації даних за допомогою Pandas.
    """
    analyze_metric: graphene.List = graphene.List(
        MetricSummaryType,
        metric_name=graphene.String(required=True)
    )

    def resolve_analyze_metric(self, info: Any, metric_name: str) -> List[MetricSummaryType]:
        search = AnalyticsRecordDocument.search().filter("term", metric_name=metric_name)
        response = search[0:10000].execute()
        if not response.hits:
            return []
        data = [{"segment": hit.segment, "value": hit.value} for hit in response]
        df = pd.DataFrame(data)
        grouped = df.groupby('segment').agg(
            count=('value', 'size'),
            sum_value=('value', 'sum'),
            avg_value=('value', 'mean')
        ).reset_index()
        return [
            MetricSummaryType(
                segment=row['segment'],
                count=int(row['count']),
                sum_value=float(row['sum_value']),
                avg_value=float(row['avg_value'])
            )
            for _, row in grouped.iterrows()
        ]


class RecommendationsQuery(graphene.ObjectType):
    """
    Клас запитів системи рекомендацій на основі інтересів та алгоритму More Like This.
    """
    get_recommendations: graphene.Field = graphene.Field(
        RecommendationsType,
        product_id=graphene.Int()
    )

    def resolve_get_recommendations(self, info: Any, product_id: Optional[int] = None) -> RecommendationsType:
        context = getattr(info, 'context', None)
        user = getattr(context, 'user', None) if context else None

        personal_items: List[Product] = []
        together_items: List[Product] = []

        if user and not user.is_anonymous:
            past_actions = UserAction.objects.filter(user=user).values_list('product_id', flat=True)[:5]
            if past_actions:
                s = ProductDocument.search().query(
                    "more_like_this",
                    fields=["name^2", "description", "brand"],
                    like=[{"_index": "products_index", "_id": str(pid)} for pid in past_actions],
                    min_term_freq=1,
                    max_query_terms=12
                )
                response = s[:4].execute()
                hit_ids = [hit.meta.id for hit in response]
                personal_items = list(Product.objects.filter(id__in=hit_ids))

        if product_id:
            other_users = UserAction.objects.filter(product_id=product_id).values_list('user_id', flat=True)
            if other_users:
                recommended_ids = UserAction.objects.filter(
                    user_id__in=other_users
                ).exclude(product_id=product_id).values_list('product_id', flat=True).distinct()[:4]
                together_items = list(Product.objects.filter(id__in=recommended_ids))

        return RecommendationsType(
            personal_recs=personal_items,
            frequently_bought_together=together_items
        )

