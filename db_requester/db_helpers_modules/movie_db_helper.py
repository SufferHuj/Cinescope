from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from db_models.db_movie_model import MovieDBModel

from .base_db_helper import BaseDBHelper


class MovieDBHelper(BaseDBHelper):
    """Хелпер для работы с фильмами в базе данных."""

    def __init__(self, db_session: Session) -> None:
        super().__init__(db_session)

    def create_test_movie(self, movie_data: dict[str, Any]) -> MovieDBModel:
        """Создаёт тестовый фильм в базе данных."""
        movie = MovieDBModel(**movie_data)
        self.db_session.add(movie)
        self.db_session.commit()
        self.db_session.refresh(movie)
        return movie

    def get_movie_by_id(self, movie_id: int) -> MovieDBModel | None:
        """Получает фильм по ID."""
        stmt = select(MovieDBModel).where(MovieDBModel.id == int(movie_id))
        return self.db_session.scalars(stmt).first()

    def get_movie_by_name(self, name: str) -> MovieDBModel | None:
        """Получает фильм по названию."""
        stmt = select(MovieDBModel).where(MovieDBModel.name == name)
        return self.db_session.scalars(stmt).first()

    def movie_exists_by_name(self, name: str) -> bool:
        """Проверяет существование фильма по названию."""
        return self.get_movie_by_name(name) is not None

    def get_movies_by_genre(self, genre_id: int) -> list[MovieDBModel]:
        """Получает все фильмы определённого жанра."""
        stmt = select(MovieDBModel).where(MovieDBModel.genre_id == genre_id)
        return list(self.db_session.scalars(stmt).all())

    def get_movies_by_price_range(self, min_price: int, max_price: int) -> list[MovieDBModel]:
        """Получает фильмы в указанном ценовом диапазоне."""
        stmt = select(MovieDBModel).where(
            MovieDBModel.price >= min_price,
            MovieDBModel.price <= max_price,
        )
        return list(self.db_session.scalars(stmt).all())

    def delete_movie(self, movie: MovieDBModel) -> None:
        """Удаляет фильм из базы данных."""
        self.db_session.delete(movie)
        self.db_session.commit()
