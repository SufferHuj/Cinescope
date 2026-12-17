from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from db_models.db_genre_model import GenreDBModel

from .base_db_helper import BaseDBHelper


class GenreDBHelper(BaseDBHelper):
    """Хелпер для работы с жанрами в базе данных."""

    def __init__(self, db_session: Session) -> None:
        super().__init__(db_session)

    def create_test_genre(self, genre_data: dict[str, Any]) -> GenreDBModel:
        """Создаёт тестовый жанр в базе данных."""
        genre = GenreDBModel(**genre_data)
        self.db_session.add(genre)
        self.db_session.commit()
        self.db_session.refresh(genre)
        return genre

    def get_genre_by_id(self, genre_id: int) -> GenreDBModel | None:
        """Получает жанр по ID."""
        stmt = select(GenreDBModel).where(GenreDBModel.id == int(genre_id))
        return self.db_session.scalars(stmt).first()

    def get_genre_by_name(self, name: str) -> GenreDBModel | None:
        """Получает жанр по названию."""
        stmt = select(GenreDBModel).where(GenreDBModel.name == name)
        return self.db_session.scalars(stmt).first()

    def genre_exists_by_name(self, name: str) -> bool:
        """Проверяет существование жанра по названию."""
        return self.get_genre_by_name(name) is not None

    def delete_genre(self, genre: GenreDBModel) -> None:
        """Удаляет жанр из базы данных."""
        self.db_session.delete(genre)
        self.db_session.commit()
