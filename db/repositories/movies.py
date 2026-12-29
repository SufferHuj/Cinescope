from typing import Any

from sqlalchemy import func, select

from db.models.movie import MovieDBModel

from .base import Repository


class MovieRepository(Repository):
    def create(self, movie_data: dict[str, Any]) -> MovieDBModel:
        movie = MovieDBModel(**movie_data)
        self._add(movie)
        return movie

    def get_by_id(self, movie_id: int) -> MovieDBModel | None:
        stmt = select(MovieDBModel).where(MovieDBModel.id == movie_id)
        return self.session.scalar(stmt)

    def get_by_name(self, name: str) -> MovieDBModel | None:
        stmt = select(MovieDBModel).where(MovieDBModel.name == name)
        return self.session.scalar(stmt)

    def exists_by_name(self, name: str) -> bool:
        return self.get_by_name(name) is not None

    def by_genre(self, genre_id: int) -> list[MovieDBModel]:
        stmt = select(MovieDBModel).where(MovieDBModel.genre_id == genre_id)
        return list(self.session.scalars(stmt))

    def by_price_range(self, min_price: int, max_price: int) -> list[MovieDBModel]:
        stmt = select(MovieDBModel).where(
            MovieDBModel.price >= min_price,
            MovieDBModel.price <= max_price,
        )
        return list(self.session.scalars(stmt))

    def count(self) -> int:
        return self.session.scalar(select(func.count()).select_from(MovieDBModel)) or 0
