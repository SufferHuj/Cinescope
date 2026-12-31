import random
from collections.abc import Iterator
from datetime import datetime
from typing import Any

import pytest
from sqlalchemy.orm import Session

from db.client import get_engine
from db.manager import DBManager
from db.models.user import UserDBModel
from enums import PaymentStatus
from utils.generators import faker, generate_user_data, generate_uuid


@pytest.fixture
def db() -> Iterator[DBManager]:
    """Внешняя транзакция откатывает даже те записи, которые тест сохранил через session.commit()."""
    with get_engine().connect() as connection:
        transaction = connection.begin()
        try:
            with Session(connection, join_transaction_mode="create_savepoint", autoflush=False) as session:
                yield DBManager(session)
        finally:
            transaction.rollback()


@pytest.fixture
def created_test_user(db: DBManager) -> UserDBModel:
    return db.users.create(generate_user_data())


@pytest.fixture
def movie_test_data() -> dict[str, Any]:
    """Генерирует уникальные тестовые данные фильма для прямой записи в БД."""
    locations = ["MSK", "SPB"]
    suffix = generate_uuid()[:8]

    return {
        "name": f"Тестовый фильм - {faker.catch_phrase()} [{suffix}]",
        "price": random.randint(100, 1000),
        "description": faker.text(max_nb_chars=200),
        "image_url": faker.image_url(),
        "location": random.choice(locations),
        "published": random.choice([True, False]),
        "rating": round(random.uniform(1.0, 5.0), 1),
        "genre_id": random.randint(1, 10),
        "created_at": datetime.now(),
    }


@pytest.fixture
def review_test_data() -> dict[str, Any]:
    """Генерирует тестовые данные отзыва для БД."""
    return {
        "text": faker.text(max_nb_chars=200),
        "rating": faker.random_int(min=1, max=5),
        "hidden": False,
        "created_at": datetime.now(),
    }


@pytest.fixture
def payment_test_data(db: DBManager, created_test_user: UserDBModel, movie_test_data: dict[str, Any]) -> dict[str, Any]:
    movie = db.movies.create(movie_test_data)
    return {
        "user_id": created_test_user.id,
        "movie_id": movie.id,
        "status": random.choice(list(PaymentStatus)),
        "amount": faker.random_int(min=100, max=2000),
        "total": faker.random_int(min=100, max=2000),
        "created_at": datetime.now(),
    }
