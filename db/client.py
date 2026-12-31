"""Модуль для ленивой инициализации подключения к БД PostgreSQL (поддерживает ENV=stage|local)."""

from functools import lru_cache

from sqlalchemy import Engine, create_engine, text
from sqlalchemy.engine import URL

from config import settings


def _build_db_url() -> URL:
    """Собирает безопасный SQLAlchemy URL для активного профиля окружения (stage или local)."""
    host = settings.active_db_host
    port = settings.active_db_port
    database = settings.active_db_name
    username = settings.active_db_username
    password = settings.active_db_password

    missing = [
        name
        for name, value in (
            ("DB_HOST", host),
            ("DB_NAME", database),
            ("DB_USERNAME", username),
            ("DB_PASSWORD", password),
        )
        if not value
    ]
    if missing:
        raise ValueError(
            f"Отсутствуют обязательные параметры подключения к БД (ENV={settings.env}): {', '.join(missing)}"
        )

    return URL.create(
        drivername="postgresql+psycopg2",
        username=username,
        password=password,
        host=host,
        port=port,
        database=database,
    )


@lru_cache(maxsize=1)
def get_engine() -> Engine:
    """Лениво создаёт и кеширует SQLAlchemy Engine при первом обращении к БД."""
    return create_engine(
        _build_db_url(),
        echo=settings.db_echo,
        pool_pre_ping=True,
    )


if __name__ == "__main__":
    with get_engine().connect() as connection:
        connection.execute(text("SELECT 1"))
        print(f"[OK] PostgreSQL ({settings.env}): {settings.active_db_host}:{settings.active_db_port}")
