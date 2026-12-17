from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from db_models.db_payment_model import PaymentDBModel

from .base_db_helper import BaseDBHelper


class PaymentDBHelper(BaseDBHelper):
    """Хелпер для работы с платежами в базе данных."""

    def __init__(self, db_session: Session) -> None:
        super().__init__(db_session)

    def create_test_payment(self, payment_data: dict[str, Any]) -> PaymentDBModel:
        """Создаёт тестовый платёж в базе данных."""
        payment = PaymentDBModel(**payment_data)
        self.db_session.add(payment)
        self.db_session.commit()
        self.db_session.refresh(payment)
        return payment

    def get_payment_by_id(self, payment_id: int) -> PaymentDBModel | None:
        """Получает платёж по ID."""
        stmt = select(PaymentDBModel).where(PaymentDBModel.id == payment_id)
        return self.db_session.scalars(stmt).first()

    def get_payments_by_user_and_movie(self, user_id: str, movie_id: int) -> list[PaymentDBModel]:
        """Получает платежи конкретного пользователя за конкретный фильм."""
        stmt = select(PaymentDBModel).where(
            PaymentDBModel.user_id == user_id,
            PaymentDBModel.movie_id == movie_id,
        )
        return list(self.db_session.scalars(stmt).all())

    def delete_payment(self, payment: PaymentDBModel) -> None:
        """Удаляет платёж из базы данных."""
        self.db_session.delete(payment)
        self.db_session.commit()
