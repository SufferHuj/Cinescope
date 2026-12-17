"""ORM-модель пользователя (таблица users)."""

from datetime import datetime
from typing import Any

from sqlalchemy import Boolean, DateTime, String
from sqlalchemy.orm import Mapped, mapped_column

from db_models.base import Base


class UserDBModel(Base):
    """Модель пользователя в БД PostgreSQL."""

    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    email: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    full_name: Mapped[str] = mapped_column(String, nullable=False)
    password: Mapped[str] = mapped_column(String, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    banned: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    roles: Mapped[str | None] = mapped_column(String, nullable=True)

    def to_dict(self) -> dict[str, Any]:
        """Преобразование объекта пользователя в словарь."""
        return {
            "id": self.id,
            "email": self.email,
            "full_name": self.full_name,
            "password": self.password,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "verified": self.verified,
            "banned": self.banned,
            "roles": self.roles,
        }

    def __repr__(self) -> str:
        return f"<User(id='{self.id}', email='{self.email}')>"
