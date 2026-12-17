import logging
import random
from collections.abc import Generator
from typing import Any

import pytest

from entities.user import User
from utils.data_generator import faker as global_faker

logger = logging.getLogger(__name__)


@pytest.fixture(scope="function")
def movie_data() -> dict[str, Any]:
    """Фикстура для генерации валидных данных фильма."""
    locations = ["MSK", "SPB"]

    return {
        "name": f"Тестовое кино - {global_faker.catch_phrase()} {global_faker.random_number(digits=4)}",
        "imageUrl": global_faker.image_url(),
        "price": random.randint(50, 500),
        "description": global_faker.text(max_nb_chars=150),
        "location": random.choice(locations),
        "published": True,
        "genreId": random.randint(1, 10),
    }


@pytest.fixture(scope="function")
def create_movie(super_admin: User, movie_data: dict[str, Any]) -> Generator[int, None, None]:
    """Создаёт тестовый фильм, возвращает его ID и удаляет фильм в teardown."""
    response = super_admin.api.movies_api.create_movie(
        movie_data=movie_data,
        expected_status=201,
    )
    created_movie_details = response.json()

    assert "id" in created_movie_details, "ID фильма отсутствует в ответе на создание"
    movie_id: int = created_movie_details["id"]

    yield movie_id

    try:
        super_admin.api.movies_api.delete_movie(movie_id=movie_id, expected_status=[200, 404])
    except Exception as exc:
        logger.warning(f"Failed to clean up movie {movie_id}: {exc}")
