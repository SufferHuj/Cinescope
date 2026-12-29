from typing import Any

from sqlalchemy import select

from db.models.genre import GenreDBModel

from .base import Repository


class GenreRepository(Repository):
    def create(self, genre_data: dict[str, Any]) -> GenreDBModel:
        genre = GenreDBModel(**genre_data)
        self._add(genre)
        return genre

    def get_by_id(self, genre_id: int) -> GenreDBModel | None:
        stmt = select(GenreDBModel).where(GenreDBModel.id == int(genre_id))
        return self.session.scalar(stmt)

    def get_by_name(self, name: str) -> GenreDBModel | None:
        stmt = select(GenreDBModel).where(GenreDBModel.name == name)
        return self.session.scalar(stmt)

    def exists_by_name(self, name: str) -> bool:
        return self.get_by_name(name) is not None
