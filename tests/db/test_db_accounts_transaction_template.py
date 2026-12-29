import allure
import pytest

from utils.generators import faker


@allure.epic("Cinescope Database")
@allure.feature("Accounts Transaction Template")
class TestDBAccountsTransactionTemplate:
    def test_account_crud_operations(self, db):
        """Поиск счёта по имени владельца."""
        user_name = f"TestUser_{faker.uuid4()}"
        initial_balance = faker.random_int(min=1000, max=5000)

        db.accounts.create(user_name, initial_balance)

        retrieved_account = db.accounts.get_by_user(user_name)
        assert retrieved_account is not None
        assert retrieved_account.user == user_name
        assert retrieved_account.balance == initial_balance
        assert db.accounts.exists_by_user(user_name)

        fake_user = f"NonExistent_{faker.uuid4()}"
        assert db.accounts.get_by_user(fake_user) is None
        assert not db.accounts.exists_by_user(fake_user)

    def test_account_balance_operations(self, db):
        """Новый баланс доступен после обновления."""
        user_name = f"BalanceUser_{faker.uuid4()}"
        account = db.accounts.create(user_name, 1000)

        assert account.balance == 1000
        db.accounts.update_balance(user_name, 1500)

        updated_account = db.accounts.get_by_user(user_name)
        assert updated_account is not None
        assert updated_account.balance == 1500

    def test_multiple_accounts_operations(self, db):
        """У каждого владельца свой баланс."""
        accounts_data = [
            (f"User1_{faker.uuid4()}", 1000),
            (f"User2_{faker.uuid4()}", 2000),
            (f"User3_{faker.uuid4()}", 500),
        ]

        accounts = [db.accounts.create(u, b) for u, b in accounts_data]

        assert len({acc.user for acc in accounts}) == 3
        for expected_user, expected_balance in accounts_data:
            found_account = db.accounts.get_by_user(expected_user)
            assert found_account is not None
            assert found_account.balance == expected_balance

    def test_accounts_transaction_template(self, db):
        """Перевод между счетами и отказ при нехватке средств."""
        stan = db.accounts.create(f"Stan_{faker.uuid4()}", 1000)
        bob = db.accounts.create(f"Bob_{faker.uuid4()}", 500)

        def transfer_money(from_user: str, to_user: str, amount: int) -> None:
            from_account = db.accounts.get_by_user(from_user)
            to_account = db.accounts.get_by_user(to_user)

            if not from_account or not to_account:
                raise ValueError("Один из аккаунтов не найден")
            if from_account.balance < amount:
                raise ValueError("Недостаточно средств на счете")

            with db.session.begin_nested():
                db.accounts.update_balance(from_user, from_account.balance - amount)
                db.accounts.update_balance(to_user, to_account.balance + amount)

        transfer_money(from_user=stan.user, to_user=bob.user, amount=200)

        updated_stan = db.accounts.get_by_user(stan.user)
        updated_bob = db.accounts.get_by_user(bob.user)
        assert updated_stan.balance == 800
        assert updated_bob.balance == 700

        with pytest.raises(ValueError, match="Недостаточно средств"):
            transfer_money(from_user=stan.user, to_user=bob.user, amount=1000)

    def test_account_to_dict_method(self, db):
        """Словарь содержит владельца и баланс."""
        user_name = f"DictUser_{faker.uuid4()}"
        account = db.accounts.create(user_name, 750)

        account_dict = account.to_dict()
        assert account_dict == {"user": user_name, "balance": 750}
