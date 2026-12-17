from datetime import datetime

from pydantic import BaseModel, Field, model_validator

from api_models.auth_model import ErrorResponse


class MovieData(BaseModel):
    """Модель данных для создания и обновления фильма."""

    name: str = Field(min_length=1, max_length=255, description="Название фильма")
    description: str = Field(min_length=1, description="Описание фильма")
    price: int = Field(ge=0, description="Цена фильма")
    genreId: int = Field(ge=1, description="Идентификатор жанра фильма")
    imageUrl: str | None = Field(default=None, description="URL изображения фильма")
    location: str | None = Field(default=None, description="Местоположение показа")
    published: bool | None = Field(default=True, description="Статус публикации фильма")
    rating: float | None = Field(default=None, ge=0, le=10, description="Рейтинг фильма от 0 до 10")


class GetMovieResponse(MovieData):
    """Модель ответа при получении информации о фильме."""

    id: int = Field(gt=0, description="Уникальный идентификатор фильма")
    createdAt: datetime | None = Field(default=None, description="Дата и время создания фильма (ISO 8601)")


class CreateMovieResponse(GetMovieResponse):
    """Модель ответа при создании нового фильма."""


class GetMoviesResponse(BaseModel):
    """Модель ответа при получении списка фильмов с пагинацией."""

    movies: list[GetMovieResponse] = Field(description="Список фильмов на текущей странице")
    count: int | None = Field(default=None, ge=0, description="Общее количество фильмов")
    page: int | None = Field(default=None, ge=1, description="Номер текущей страницы")
    pageSize: int | None = Field(default=None, ge=1, description="Размер страницы")


class MovieFilterParams(BaseModel):
    """Модель параметров фильтрации фильмов."""

    page: int | None = Field(default=1, ge=1, description="Номер страницы")
    pageSize: int | None = Field(default=10, ge=1, le=100, description="Размер страницы")
    minPrice: int | None = Field(default=None, ge=0, description="Минимальная цена фильма")
    maxPrice: int | None = Field(default=None, ge=0, description="Максимальная цена фильма")
    locations: str | None = Field(default=None, description="Местоположение показа")
    published: bool | None = Field(default=None, description="Статус публикации")
    genreId: int | None = Field(default=None, ge=1, description="Идентификатор жанра")
    order: str | None = Field(default=None, description="Порядок сортировки")
    createdAt: str | None = Field(default=None, description="Фильтр по дате создания")

    @model_validator(mode="after")
    def validate_price_range(self) -> "MovieFilterParams":
        """Проверяет корректность диапазона цен."""
        if self.minPrice is not None and self.maxPrice is not None and self.minPrice > self.maxPrice:
            raise ValueError("Минимальная цена не может быть больше максимальной")
        return self


class MovieErrorResponse(ErrorResponse):
    """Модель ответа при ошибке в операциях с фильмами."""

    movieId: int | None = Field(default=None, description="ID фильма, связанного с ошибкой")
