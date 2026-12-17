"""ORM-модель платежа (таблица payments)."""

from datetime import datetime
from typing import Any

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from constants import PaymentStatus
from db_models.base import Base


class PaymentDBModel(Base):
    """Модель платежа в БД PostgreSQL."""

    __tablename__ = "payments"
    __mapper_args__ = {"confirm_deleted_rows": False}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[str] = mapped_column(String, nullable=False)
    movie_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("movies.id", onupdate="CASCADE", ondelete="CASCADE"),
        nullable=False,
    )
    status: Mapped[PaymentStatus] = mapped_column(Enum(PaymentStatus, name="Status"), nullable=False)
    amount: Mapped[int] = mapped_column(Integer, nullable=False)
    total: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)

    def to_dict(self) -> dict[str, Any]:
        """Преобразование объекта платежа в словарь."""
        return {
            "id": self.id,
            "user_id": self.user_id,
            "movie_id": self.movie_id,
            "status": self.status.value if self.status else None,
            "amount": self.amount,
            "total": self.total,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

    def __repr__(self) -> str:
        return (
            f"<Payment(id={self.id}, user_id='{self.user_id}', "
            f"movie_id={self.movie_id}, status='{self.status}', total={self.total})>"
        )
