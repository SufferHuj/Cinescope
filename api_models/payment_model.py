from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field

from api_models.auth_model import ErrorResponse


class CreatePaymentResponse(BaseModel):
    """Модель ответа при создании платежа."""

    status: str = Field(description="Статус платежа (SUCCESS, INVALID_CARD, ERROR)")
    id: str | int | None = Field(default=None, description="Уникальный идентификатор платежа")
    amount: int | None = Field(default=None, description="Сумма платежа")
    movieId: int | None = Field(default=None, description="Идентификатор фильма")
    userId: str | None = Field(default=None, description="Идентификатор пользователя")
    createdAt: datetime | None = Field(default=None, description="Дата создания платежа (ISO 8601)")


class PaymentInfo(BaseModel):
    """Модель информации о платеже."""

    id: int = Field(gt=0, description="Уникальный идентификатор платежа")
    status: str = Field(description="Статус платежа")
    amount: int = Field(gt=0, description="Сумма платежа")
    total: int = Field(gt=0, description="Общая сумма платежа")
    movieId: int = Field(gt=0, description="Идентификатор фильма")
    userId: str = Field(min_length=1, description="Идентификатор пользователя")
    createdAt: datetime = Field(description="Дата и время создания платежа (ISO 8601)")
    movie: dict[str, Any] | None = Field(default=None, description="Информация о фильме")
    user: dict[str, Any] | None = Field(default=None, description="Информация о пользователе")


class GetAllPaymentsResponse(BaseModel):
    """Модель ответа при получении всех платежей с пагинацией."""

    payments: list[PaymentInfo] = Field(description="Список платежей на текущей странице")
    count: int = Field(ge=0, description="Общее количество платежей")
    page: int = Field(ge=1, description="Номер текущей страницы")
    pageSize: int = Field(ge=1, description="Размер страницы")
    pageCount: int = Field(ge=0, description="Общее количество страниц")


class PaymentErrorResponse(ErrorResponse):
    """Модель ответа при ошибке в платёжной системе."""

    details: dict[str, Any] | None = Field(default=None, description="Дополнительные детали ошибки")
