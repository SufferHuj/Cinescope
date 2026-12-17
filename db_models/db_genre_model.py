"""ORM-модель жанра фильма (таблица genres)."""

from typing import Any

from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from db_models.base import Base


class GenreDBModel(Base):
    """Модель жанра в БД PostgreSQL."""

    __tablename__ = "genres"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String, unique=True, nullable=False)

    def to_dict(self) -> dict[str, Any]:
        """Преобразование объекта жанра в словарь."""
        return {
            "id": self.id,
            "name": self.name,
        }

    def __repr__(self) -> str:
        return f"<Genre(id={self.id}, name='{self.name}')>"
