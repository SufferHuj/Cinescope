from pydantic import BaseModel, Field


class GetGenreResponse(BaseModel):
    """Модель ответа при получении информации о жанре."""

    id: int = Field(gt=0, description="Уникальный идентификатор жанра")
    name: str = Field(max_length=100, description="Название жанра")


class CreateGenreResponse(GetGenreResponse):
    """Модель ответа при создании нового жанра."""

    name: str = Field(min_length=1, max_length=100, description="Непустое название жанра")
