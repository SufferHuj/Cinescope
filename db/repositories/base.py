from sqlalchemy.orm import Session

from db.models.base import Base


class Repository:
    """Транзакцией управляет вызывающий код. flush сразу проверяет ограничения БД."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def _add(self, obj: Base) -> None:
        self.session.add(obj)
        self.session.flush()
        self.session.refresh(obj)

    def delete(self, obj: Base) -> None:
        self.session.delete(obj)
        self.session.flush()
