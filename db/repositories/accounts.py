from sqlalchemy import select

from db.models.account import AccountTransactionTemplate

from .base import Repository


class AccountRepository(Repository):
    def create(self, user_name: str, balance: int) -> AccountTransactionTemplate:
        account = AccountTransactionTemplate(user=user_name, balance=balance)
        self._add(account)
        return account

    def get_by_user(self, user_name: str) -> AccountTransactionTemplate | None:
        stmt = select(AccountTransactionTemplate).where(AccountTransactionTemplate.user == user_name)
        return self.session.scalar(stmt)

    def exists_by_user(self, user_name: str) -> bool:
        return self.get_by_user(user_name) is not None

    def update_balance(self, user_name: str, new_balance: int) -> bool:
        account = self.get_by_user(user_name)
        if not account:
            raise ValueError(f"Аккаунт с именем пользователя '{user_name}' не найден")
        account.balance = new_balance
        self.session.flush()
        return True

    def list_all(self) -> list[AccountTransactionTemplate]:
        stmt = select(AccountTransactionTemplate)
        return list(self.session.scalars(stmt))

    def delete_by_user(self, user_name: str) -> bool:
        account = self.get_by_user(user_name)
        if account:
            self.delete(account)
            return True
        return False
