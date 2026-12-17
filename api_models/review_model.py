from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class BaseReviewResponse(BaseModel):
    """Базовая модель отзыва в ответах API."""

    model_config = ConfigDict(from_attributes=True)

    userId: str = Field(min_length=1, description="ID пользователя, создавшего отзыв")
    text: str | None = Field(default=None, description="Текст отзыва")
    rating: int = Field(ge=1, le=5, description="Рейтинг фильма от 1 до 5")
    createdAt: datetime | None = Field(default=None, description="Дата создания отзыва (ISO 8601)")


class CreateReviewResponse(BaseReviewResponse):
    """Модель ответа при создании отзыва к фильму."""

    text: str = Field(description="Текст отзыва")
    createdAt: datetime = Field(description="Дата создания отзыва")
    user: dict[str, Any] = Field(description="Информация о пользователе")


class GetReviewResponse(BaseReviewResponse):
    """Модель ответа при получении отзыва к фильму."""

    movieId: int | None = Field(default=None, description="ID фильма")
    updatedAt: datetime | None = Field(default=None, description="Дата обновления отзыва")
    isHidden: bool | None = Field(default=None, description="Флаг скрытия отзыва")
    hidden: bool | None = Field(default=None, description="Флаг скрытия отзыва")
    userName: str | None = Field(default=None, description="Имя пользователя")
    user: dict[str, Any] | None = Field(default=None, description="Информация о пользователе")


class UpdateReviewResponse(BaseReviewResponse):
    """Модель ответа при обновлении отзыва к фильму."""

    movieId: int = Field(gt=0, description="ID фильма")
    hidden: bool = Field(description="Статус скрытия отзыва")
    text: str = Field(description="Обновлённый текст отзыва")
    createdAt: datetime = Field(description="Дата создания отзыва")


class HideShowReviewResponse(CreateReviewResponse):
    """Модель ответа при скрытии или показе отзыва к фильму."""
