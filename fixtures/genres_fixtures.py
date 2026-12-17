import logging
from collections.abc import Generator
from typing import Any

import pytest

from entities.user import User
from utils.data_generator import faker as global_faker

logger = logging.getLogger(__name__)


@pytest.fixture(scope="function")
def genre_data() -> dict[str, str]:
    """Фикстура для генерации валидных данных жанра."""
    return {
        "name": f"Тестовый жанр - {global_faker.word()}{global_faker.random_number(digits=5, fix_len=True)}",
    }


@pytest.fixture(scope="function")
def created_genre(super_admin: User, genre_data: dict[str, str]) -> Generator[dict[str, Any], None, None]:
    """Создаёт жанр и гарантированно удаляет его в teardown."""
    response = super_admin.api.genres_api.create_genre(
        genre_data=genre_data,
        expected_status=201,
    )
    genre = response.json()

    yield genre

    try:
        super_admin.api.genres_api.delete_genre_by_id(genre_id=genre["id"], expected_status=[200, 404])
    except Exception as exc:
        logger.warning(f"Failed to clean up genre {genre.get('id')}: {exc}")
