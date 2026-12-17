"""Централизованная конфигурация проекта на базе pydantic-settings."""

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Настройки тестового окружения, загружаемые из переменных окружения и файла .env."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        populate_by_name=True,
    )

    # URLs сервисов
    auth_base_url: str = Field(
        default="https://auth.dev-cinescope.coconutqa.ru",
        alias="AUTH_BASE_URL",
    )
    movies_base_url: str = Field(
        default="https://api.dev-cinescope.coconutqa.ru",
        alias="MOVIES_BASE_URL",
    )
    payment_base_url: str = Field(
        default="https://payment.dev-cinescope.coconutqa.ru",
        alias="PAYMENT_BASE_URL",
    )
    ui_base_url: str = Field(
        default="https://dev-cinescope.coconutqa.ru",
        alias="UI_BASE_URL",
    )
    demoqa_base_url: str = Field(
        default="https://demoqa.com",
        alias="DEMOQA_BASE_URL",
    )

    # Учётные данные Super Admin
    super_admin_username: str | None = Field(default=None, alias="SUPER_ADMIN_USERNAME")
    super_admin_password: str | None = Field(default=None, alias="SUPER_ADMIN_PASSWORD")

    # Параметры подключения к PostgreSQL
    db_movies_host: str | None = Field(default=None, alias="DB_MOVIES_HOST")
    db_movies_port: int = Field(default=5432, alias="DB_MOVIES_PORT")
    db_movies_name: str | None = Field(default=None, alias="DB_MOVIES_NAME")
    db_movies_username: str | None = Field(default=None, alias="DB_MOVIES_USERNAME")
    db_movies_password: str | None = Field(default=None, alias="DB_MOVIES_PASSWORD")
    db_echo: bool = Field(default=False, alias="DB_ECHO")

    # Параметры запуска тестов
    api_timeout: int = Field(default=15, alias="API_TIMEOUT")
    ui_headless: bool = Field(default=True, alias="UI_HEADLESS")
    ui_slow_mo: int = Field(default=0, alias="UI_SLOW_MO")
    ui_timeout: int = Field(default=15_000, alias="UI_TIMEOUT")


settings = Settings()
