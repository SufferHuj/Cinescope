from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from db_models.db_user_model import UserDBModel

from .base_db_helper import BaseDBHelper


class UserDBHelper(BaseDBHelper):
    """Хелпер для работы с пользователями в базе данных."""

    def __init__(self, db_session: Session) -> None:
        super().__init__(db_session)

    def create_test_user(self, user_data: dict[str, Any]) -> UserDBModel:
        """Создаёт тестового пользователя в базе данных."""
        user = UserDBModel(**user_data)
        self.db_session.add(user)
        self.db_session.commit()
        self.db_session.refresh(user)
        return user

    def get_user_by_id(self, user_id: str) -> UserDBModel | None:
        """Получает пользователя по ID."""
        stmt = select(UserDBModel).where(UserDBModel.id == str(user_id))
        return self.db_session.scalars(stmt).first()

    def get_user_by_email(self, email: str) -> UserDBModel | None:
        """Получает пользователя по email."""
        stmt = select(UserDBModel).where(UserDBModel.email == email)
        return self.db_session.scalars(stmt).first()

    def user_exists_by_email(self, email: str) -> bool:
        """Проверяет существование пользователя по email."""
        return self.get_user_by_email(email) is not None

    def delete_user(self, user: UserDBModel) -> None:
        """Удаляет пользователя из базы данных."""
        self.db_session.delete(user)
        self.db_session.commit()
