"""Модуль для ленивой инициализации подключения к БД PostgreSQL."""

from functools import lru_cache

from sqlalchemy import Engine, create_engine, text
from sqlalchemy.engine import URL
from sqlalchemy.orm import Session, sessionmaker

from config import settings


def _build_db_url() -> URL:
    """Собирает безопасный SQLAlchemy URL и проверяет наличие обязательных параметров."""
    missing = [
        env_name
        for env_name, value in (
            ("DB_MOVIES_HOST", settings.db_movies_host),
            ("DB_MOVIES_NAME", settings.db_movies_name),
            ("DB_MOVIES_USERNAME", settings.db_movies_username),
            ("DB_MOVIES_PASSWORD", settings.db_movies_password),
        )
        if not value
    ]
    if missing:
        raise ValueError(f"Отсутствуют обязательные переменные окружения для БД: {', '.join(missing)}")

    return URL.create(
        drivername="postgresql+psycopg2",
        username=settings.db_movies_username,
        password=settings.db_movies_password,
        host=settings.db_movies_host,
        port=settings.db_movies_port,
        database=settings.db_movies_name,
    )


@lru_cache(maxsize=1)
def get_engine() -> Engine:
    """Лениво создаёт и кеширует SQLAlchemy Engine при первом обращении к БД."""
    return create_engine(
        _build_db_url(),
        echo=settings.db_echo,
        pool_pre_ping=True,
    )


@lru_cache(maxsize=1)
def get_session_factory() -> sessionmaker[Session]:
    """Возвращает фабрику сессий SQLAlchemy."""
    return sessionmaker(autocommit=False, autoflush=False, bind=get_engine())


def get_db_session() -> Session:
    """Создаёт новую сессию БД."""
    return get_session_factory()()


if __name__ == "__main__":
    session = get_db_session()
    try:
        session.execute(text("SELECT 1"))
        print(f"[OK] Database connection successful: {settings.db_movies_host}:{settings.db_movies_port}/{settings.db_movies_name}")
    finally:
        session.close()
