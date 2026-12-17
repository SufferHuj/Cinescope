from collections.abc import Sequence

from sqlalchemy import func, inspect, select
from sqlalchemy.orm import Session
from sqlalchemy.orm.exc import ObjectDeletedError

from db_models.base import Base
from db_models.db_movie_model import MovieDBModel
from db_models.db_user_model import UserDBModel


class BaseDBHelper:
    """Базовый класс для всех доменных хелперов базы данных."""

    def __init__(self, db_session: Session) -> None:
        self.db_session = db_session

    def cleanup_test_data(self, objects_to_delete: Sequence[Base | None]) -> None:
        """Безопасно удаляет переданные ORM-объекты после теста (учитывая ON DELETE CASCADE)."""
        if not self.db_session.is_active:
            self.db_session.rollback()

        for obj in objects_to_delete:
            if obj is None:
                continue
            try:
                state = inspect(obj)
                if state.was_deleted:
                    continue
                target = obj if obj in self.db_session else self.db_session.merge(obj)
                self.db_session.delete(target)
                self.db_session.commit()
            except ObjectDeletedError:
                self.db_session.rollback()

    def get_total_movies_count(self) -> int:
        """Получает общее количество фильмов в базе данных."""
        stmt = select(func.count()).select_from(MovieDBModel)
        return int(self.db_session.scalar(stmt) or 0)

    def get_total_users_count(self) -> int:
        """Получает общее количество пользователей в базе данных."""
        stmt = select(func.count()).select_from(UserDBModel)
        return int(self.db_session.scalar(stmt) or 0)
