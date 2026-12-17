"""Централизованная конфигурация проекта на базе pydantic-settings."""

from typing import Literal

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

    # Профиль окружения: 'stage' (удалённый стенд) или 'local' (локальный Docker PostgreSQL)
    env: Literal["stage", "local"] = Field(default="stage", alias="ENV")
    stage_healthcheck: bool = Field(default=True, alias="STAGE_HEALTHCHECK")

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

    # Параметры подключения к Stage PostgreSQL
    db_movies_host: str | None = Field(default=None, alias="DB_MOVIES_HOST")
    db_movies_port: int = Field(default=5432, alias="DB_MOVIES_PORT")
    db_movies_name: str | None = Field(default=None, alias="DB_MOVIES_NAME")
    db_movies_username: str | None = Field(default=None, alias="DB_MOVIES_USERNAME")
    db_movies_password: str | None = Field(default=None, alias="DB_MOVIES_PASSWORD")
    db_echo: bool = Field(default=False, alias="DB_ECHO")

    # Параметры подключения к локальному PostgreSQL (docker-compose.yml) при ENV=local
    local_db_host: str = Field(default="localhost", alias="LOCAL_DB_HOST")
    local_db_port: int = Field(default=5433, alias="LOCAL_DB_PORT")
    local_db_name: str = Field(default="cinescope_local", alias="LOCAL_DB_NAME")
    local_db_username: str = Field(default="cinescope", alias="LOCAL_DB_USERNAME")
    local_db_password: str = Field(default="cinescope_local_pass", alias="LOCAL_DB_PASSWORD")

    # Параметры запуска тестов
    api_timeout: int = Field(default=15, alias="API_TIMEOUT")
    ui_headless: bool = Field(default=True, alias="UI_HEADLESS")
    ui_slow_mo: int = Field(default=0, alias="UI_SLOW_MO")
    ui_timeout: int = Field(default=15_000, alias="UI_TIMEOUT")

    @property
    def active_db_host(self) -> str | None:
        return self.local_db_host if self.env == "local" else self.db_movies_host

    @property
    def active_db_port(self) -> int:
        return self.local_db_port if self.env == "local" else self.db_movies_port

    @property
    def active_db_name(self) -> str | None:
        return self.local_db_name if self.env == "local" else self.db_movies_name

    @property
    def active_db_username(self) -> str | None:
        return self.local_db_username if self.env == "local" else self.db_movies_username

    @property
    def active_db_password(self) -> str | None:
        return self.local_db_password if self.env == "local" else self.db_movies_password


settings = Settings()
