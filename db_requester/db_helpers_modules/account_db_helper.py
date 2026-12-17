from sqlalchemy import select
from sqlalchemy.orm import Session

from db_models.db_account_transaction_template_model import AccountTransactionTemplate

from .base_db_helper import BaseDBHelper


class AccountDBHelper(BaseDBHelper):
    """Хелпер для работы со счетами (accounts_transaction_template) в базе данных."""

    def __init__(self, db_session: Session) -> None:
        super().__init__(db_session)

    def create_test_account(self, user_name: str, balance: int) -> AccountTransactionTemplate:
        """Создаёт тестовый счёт в базе данных."""
        account = AccountTransactionTemplate(user=user_name, balance=balance)
        self.db_session.add(account)
        self.db_session.commit()
        self.db_session.refresh(account)
        return account

    def get_account_by_user(self, user_name: str) -> AccountTransactionTemplate | None:
        """Получает счёт по имени пользователя."""
        stmt = select(AccountTransactionTemplate).where(AccountTransactionTemplate.user == user_name)
        return self.db_session.scalars(stmt).first()

    def account_exists_by_user(self, user_name: str) -> bool:
        """Проверяет существование счёта по имени пользователя."""
        return self.get_account_by_user(user_name) is not None

    def update_account_balance(self, user_name: str, new_balance: int) -> bool:
        """Обновляет баланс счёта."""
        account = self.get_account_by_user(user_name)
        if not account:
            raise ValueError(f"Аккаунт с именем пользователя '{user_name}' не найден")
        account.balance = new_balance
        self.db_session.commit()
        return True

    def get_all_accounts(self) -> list[AccountTransactionTemplate]:
        """Получает все счета из базы данных."""
        stmt = select(AccountTransactionTemplate)
        return list(self.db_session.scalars(stmt).all())

    def delete_account_by_user(self, user_name: str) -> bool:
        """Удаляет счёт по имени пользователя."""
        account = self.get_account_by_user(user_name)
        if account:
            self.db_session.delete(account)
            self.db_session.commit()
            return True
        return False
