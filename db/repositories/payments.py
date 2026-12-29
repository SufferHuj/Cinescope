from typing import Any

from sqlalchemy import select

from db.models.payment import PaymentDBModel

from .base import Repository


class PaymentRepository(Repository):
    def create(self, payment_data: dict[str, Any]) -> PaymentDBModel:
        payment = PaymentDBModel(**payment_data)
        self._add(payment)
        return payment

    def get_by_id(self, payment_id: int) -> PaymentDBModel | None:
        stmt = select(PaymentDBModel).where(PaymentDBModel.id == payment_id)
        return self.session.scalar(stmt)

    def by_user_and_movie(self, user_id: str, movie_id: int) -> list[PaymentDBModel]:
        stmt = select(PaymentDBModel).where(
            PaymentDBModel.user_id == user_id,
            PaymentDBModel.movie_id == movie_id,
        )
        return list(self.session.scalars(stmt))
