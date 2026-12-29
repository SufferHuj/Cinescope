import random

import pytest

from utils.generators import faker


@pytest.fixture(scope="function")
def review_data():
    """Фикстура для генерации валидных данных отзыва"""

    return {"rating": random.randint(1, 5), "text": f"Тестовый отзыв - {faker.text(max_nb_chars=100)}"}
