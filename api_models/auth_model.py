from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field, field_serializer, model_validator

from constants import Roles

EMAIL_REGEX = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"


class RegisterUserRequest(BaseModel):
    """Модель данных для регистрации и создания пользователя."""

    email: str = Field(pattern=EMAIL_REGEX, description="Email пользователя")
    fullName: str = Field(min_length=1, max_length=100, description="Полное имя пользователя")
    password: str = Field(min_length=8, description="Пароль минимум 8 символов")
    passwordRepeat: str = Field(min_length=8, max_length=32, description="Повтор пароля")
    roles: list[Roles] = Field(default_factory=lambda: [Roles.USER])
    verified: bool | None = None
    banned: bool | None = None

    @field_serializer("roles")
    def serialize_roles(self, roles: list[Roles]) -> list[str]:
        """Сериализует Enum ролей в список строк."""
        return [role.value for role in roles]

    @model_validator(mode="after")
    def check_passwords_match(self) -> "RegisterUserRequest":
        """Проверяет совпадение пароля и повтора пароля."""
        if self.password != self.passwordRepeat:
            raise ValueError("Пароли не совпадают")
        return self


class BaseUserResponse(BaseModel):
    """Базовая модель данных пользователя в ответах API."""

    email: str = Field(pattern=EMAIL_REGEX, description="Email пользователя")
    fullName: str = Field(min_length=1, max_length=100, description="Полное имя пользователя")
    roles: list[Roles]
    verified: bool | None = None
    banned: bool | None = None
    createdAt: datetime | None = Field(default=None, description="Дата и время создания (ISO 8601)")


class RegisterUserResponse(BaseUserResponse):
    """Модель ответа при регистрации пользователя."""

    id: str = Field(min_length=1, description="Уникальный идентификатор пользователя")


class LoginUserResponse(BaseModel):
    """Модель ответа при успешном входе в систему."""

    accessToken: str = Field(min_length=1, description="JWT access-токен")
    refreshToken: str = Field(min_length=1, description="JWT refresh-токен")
    user: RegisterUserResponse
    expiresIn: int | None = None


class ErrorResponse(BaseModel):
    """Универсальная модель ответа API при ошибке."""

    error: str | dict[str, Any] | None = Field(default=None, description="Тип или объект ошибки")
    message: str | list[str] | None = Field(default=None, description="Сообщение об ошибке")
    statusCode: int | None = Field(default=None, description="HTTP статус-код")
