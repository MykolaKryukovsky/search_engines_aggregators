import pytest
from typing import Any

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from graphene.test import Client


User = get_user_model()


@pytest.mark.django_db
def test_user_model_validation() -> None:
    """
    Тест перевірки кастомної моделі User та валідації ролей.
    """
    user = User.objects.create_user(username="dev_user", email="dev@test.com", role="DEVELOPER")
    assert user.role == "DEVELOPER"
    assert user.karma == 0

    invalid_user = User(username="bad_user", email="bad@test.com", role="INVALID_ROLE")
    with pytest.raises(ValidationError):
        invalid_user.clean()


@pytest.mark.django_db
def test_graphql_register_mutation(graphql_client: Client) -> None:
    """
    Тест GraphQL мутації реєстрації нового користувача.
    """
    mutation = """
        mutation {
            register(username: "new_dev", email: "new@test.com", password: "securepassword123", role: "DEVELOPER") {
                user {
                    username
                    role
                }
            }
        }
    """
    result = graphql_client.execute(mutation)
    assert "errors" not in result
    assert result["data"]["register"]["user"]["username"] == "new_dev"
    assert result["data"]["register"]["user"]["role"] == "DEVELOPER"
