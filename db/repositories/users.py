from typing import Any

from sqlalchemy import func, select

from db.models.user import UserDBModel

from .base import Repository


class UserRepository(Repository):
    def create(self, user_data: dict[str, Any]) -> UserDBModel:
        user = UserDBModel(**user_data)
        self._add(user)
        return user

    def get_by_id(self, user_id: str) -> UserDBModel | None:
        stmt = select(UserDBModel).where(UserDBModel.id == user_id)
        return self.session.scalar(stmt)

    def get_by_email(self, email: str) -> UserDBModel | None:
        stmt = select(UserDBModel).where(UserDBModel.email == email)
        return self.session.scalar(stmt)

    def exists_by_email(self, email: str) -> bool:
        return self.get_by_email(email) is not None

    def count(self) -> int:
        return self.session.scalar(select(func.count()).select_from(UserDBModel)) or 0
