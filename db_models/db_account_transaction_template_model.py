"""ORM-модель шаблона транзакций счетов (таблица accounts_transaction_template)."""

from typing import Any

from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from db_models.base import Base


class AccountTransactionTemplate(Base):
    """Модель шаблона транзакций счетов в БД PostgreSQL."""

    __tablename__ = "accounts_transaction_template"

    user: Mapped[str] = mapped_column(String, primary_key=True, comment="Имя пользователя (первичный ключ)")
    balance: Mapped[int] = mapped_column(Integer, nullable=False, default=0, comment="Баланс пользователя")

    def to_dict(self) -> dict[str, Any]:
        """Преобразование объекта счёта в словарь."""
        return {
            "user": self.user,
            "balance": self.balance,
        }

    def __repr__(self) -> str:
        return f"<AccountTransactionTemplate(user='{self.user}', balance={self.balance})>"
