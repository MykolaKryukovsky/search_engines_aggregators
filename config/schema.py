import graphene
import users.schema
import news.schema
import jobs.schema
import products.schema

class Query(
    users.schema.Query,
    news.schema.Query,
    jobs.schema.Query,
    products.schema.Query,
    products.schema.AnalyticsQuery,
    products.schema.RecommendationsQuery,
    graphene.ObjectType
):
    """
    Кореневий клас GraphQL Query, що об'єднує запити з усіх доменних модулів системи.
    """
    hello: graphene.String = graphene.String(
        default_value="Усі модулі (Новини, Вакансії, Товари, Юзери, Аналітика) успішно підключені!"
    )

class Mutation(
    users.schema.Mutation,
    jobs.schema.Mutation,
    graphene.ObjectType
):
    """
    Кореневий клас GraphQL Mutation, що об'єднує мутації з усіх доменних модулів системи.
    """
    pass

schema: graphene.Schema = graphene.Schema(query=Query, mutation=Mutation)
