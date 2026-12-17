import random
from collections.abc import Callable, Generator
from datetime import datetime
from typing import Any

import pytest
from sqlalchemy.orm import Session

from constants import PaymentStatus
from db_models.db_user_model import UserDBModel
from db_requester.db_client import get_db_session
from db_requester.db_helpers import DBHelper
from utils.data_generator import DataGenerator
from utils.data_generator import faker as global_faker


@pytest.fixture(scope="function")
def db_session() -> Generator[Session, None, None]:
    """Изолированная сессия БД на каждый тест с автоматическим rollback и закрытием."""
    session = get_db_session()
    try:
        yield session
    finally:
        session.rollback()
        session.close()


@pytest.fixture(scope="function")
def db_helper(db_session: Session) -> DBHelper:
    """Экземпляр DBHelper с сессией текущего теста."""
    return DBHelper(db_session)


@pytest.fixture(scope="function")
def created_test_user(db_helper: DBHelper) -> Generator[UserDBModel, None, None]:
    """Создаёт тестового пользователя напрямую в БД и удаляет его в teardown."""
    user = db_helper.users.create_test_user(DataGenerator.generate_user_data())
    yield user
    db_helper.cleanup_test_data([user])


@pytest.fixture(scope="function")
def movie_test_data() -> dict[str, Any]:
    """Генерирует уникальные тестовые данные фильма для прямой записи в БД."""
    locations = ["MSK", "SPB"]
    suffix = DataGenerator.generation_random_uuid()[:8]

    return {
        "name": f"Тестовый фильм - {global_faker.catch_phrase()} [{suffix}]",
        "price": random.randint(100, 1000),
        "description": global_faker.text(max_nb_chars=200),
        "image_url": global_faker.image_url(),
        "location": random.choice(locations),
        "published": random.choice([True, False]),
        "rating": round(random.uniform(1.0, 5.0), 1),
        "genre_id": random.randint(1, 10),
        "created_at": datetime.now(),
    }


@pytest.fixture(scope="function")
def review_test_data() -> dict[str, Any]:
    """Генерирует тестовые данные отзыва для БД."""
    return {
        "text": global_faker.text(max_nb_chars=200),
        "rating": global_faker.random_int(min=1, max=5),
        "hidden": False,
        "created_at": datetime.now(),
    }


@pytest.fixture(scope="function")
def payment_test_data() -> Callable[..., dict[str, Any]]:
    """Фабрика тестовых данных платежа для БД-тестов."""

    def _create_payment_data(
        user_id: str | None = None,
        movie_id: int | None = None,
        status: PaymentStatus | None = None,
    ) -> dict[str, Any]:
        return {
            "user_id": user_id or DataGenerator.generation_random_uuid(),
            "movie_id": movie_id if movie_id is not None else 1,
            "status": status or random.choice(list(PaymentStatus)),
            "amount": global_faker.random_int(min=100, max=2000),
            "total": global_faker.random_int(min=100, max=2000),
            "created_at": datetime.now(),
        }

    return _create_payment_data
