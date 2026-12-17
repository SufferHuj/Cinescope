from pydantic import BaseModel, Field

from api_models.auth_model import BaseUserResponse


class CreateUserResponse(BaseUserResponse):
    """Модель ответа при создании нового пользователя."""

    id: str = Field(min_length=1, description="Уникальный идентификатор пользователя")


class GetUserResponse(CreateUserResponse):
    """Модель ответа при получении информации о пользователе."""


class UpdateUserResponse(BaseUserResponse):
    """Модель ответа при обновлении информации о пользователе."""

    id: str | None = None


class GetUsersResponse(BaseModel):
    """Модель ответа при получении списка пользователей с пагинацией."""

    users: list[GetUserResponse]
    count: int = Field(ge=0, description="Общее количество пользователей")
    page: int = Field(ge=1, description="Номер текущей страницы")
    pageSize: int = Field(ge=1, description="Размер страницы")
