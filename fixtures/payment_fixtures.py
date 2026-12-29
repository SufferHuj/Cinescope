from typing import Any

import pytest

from resources.test_card_data import PaymentCardData
from utils.generators import faker


@pytest.fixture(scope="function")
def payment_request_data(create_movie: int) -> dict[str, Any]:
    """Фикстура для генерации данных для создания платежа."""
    return {
        "movieId": create_movie,
        "amount": faker.random_int(min=100, max=10000),
        "card": PaymentCardData.VALID_CARD.copy(),
    }
