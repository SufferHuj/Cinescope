"""ORM-модель отзыва к фильму (таблица reviews)."""

from datetime import datetime
from typing import Any

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from db_models.base import Base


class ReviewDBModel(Base):
    """Модель отзыва в БД PostgreSQL."""

    __tablename__ = "reviews"

    movie_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[str] = mapped_column(
        String,
        ForeignKey("users.id", onupdate="CASCADE", ondelete="CASCADE"),
        primary_key=True,
    )
    hidden: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    text: Mapped[str | None] = mapped_column(Text, nullable=True)
    rating: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)

    def to_dict(self) -> dict[str, Any]:
        """Преобразование объекта отзыва в словарь."""
        return {
            "movie_id": self.movie_id,
            "user_id": self.user_id,
            "hidden": self.hidden,
            "text": self.text,
            "rating": self.rating,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

    def __repr__(self) -> str:
        return (
            f"<Review(movie_id={self.movie_id}, user_id='{self.user_id}', rating={self.rating}, hidden={self.hidden})>"
        )
