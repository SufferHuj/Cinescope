import allure
import pytest

from utils.data_generator import faker


@allure.epic("Cinescope Database")
@allure.feature("Accounts Transaction Template")
class TestDBAccountsTransactionTemplate:
    """Класс тестов для работы с таблицей счетов (accounts_transaction_template)."""

    def test_account_crud_operations(self, db_helper):
        """Тест базовых CRUD операций со счетами."""
        user_name = f"TestUser_{faker.uuid4()}"
        initial_balance = faker.random_int(min=1000, max=5000)

        account = db_helper.accounts.create_test_account(user_name, initial_balance)

        try:
            retrieved_account = db_helper.accounts.get_account_by_user(user_name)
            assert retrieved_account is not None
            assert retrieved_account.user == user_name
            assert retrieved_account.balance == initial_balance
            assert db_helper.accounts.account_exists_by_user(user_name)

            fake_user = f"NonExistent_{faker.uuid4()}"
            assert db_helper.accounts.get_account_by_user(fake_user) is None
            assert not db_helper.accounts.account_exists_by_user(fake_user)
        finally:
            db_helper.cleanup_test_data([account])

    def test_account_balance_operations(self, db_helper):
        """Тест обновления баланса счёта."""
        user_name = f"BalanceUser_{faker.uuid4()}"
        account = db_helper.accounts.create_test_account(user_name, 1000)

        try:
            assert account.balance == 1000
            db_helper.accounts.update_account_balance(user_name, 1500)

            updated_account = db_helper.accounts.get_account_by_user(user_name)
            assert updated_account is not None
            assert updated_account.balance == 1500
        finally:
            db_helper.cleanup_test_data([account])

    def test_multiple_accounts_operations(self, db_helper):
        """Тест операций с несколькими счетами."""
        accounts_data = [
            (f"User1_{faker.uuid4()}", 1000),
            (f"User2_{faker.uuid4()}", 2000),
            (f"User3_{faker.uuid4()}", 500),
        ]

        accounts = [db_helper.accounts.create_test_account(u, b) for u, b in accounts_data]

        try:
            assert len({acc.user for acc in accounts}) == 3
            for expected_user, expected_balance in accounts_data:
                found_account = db_helper.accounts.get_account_by_user(expected_user)
                assert found_account is not None
                assert found_account.balance == expected_balance
        finally:
            db_helper.cleanup_test_data(accounts)

    def test_accounts_transaction_template(self, db_helper):
        """Тест перевода средств между двумя счетами и проверки недостатка баланса."""
        stan = db_helper.accounts.create_test_account(f"Stan_{faker.uuid4()}", 1000)
        bob = db_helper.accounts.create_test_account(f"Bob_{faker.uuid4()}", 500)

        def transfer_money(from_user: str, to_user: str, amount: int) -> None:
            from_account = db_helper.accounts.get_account_by_user(from_user)
            to_account = db_helper.accounts.get_account_by_user(to_user)

            if not from_account or not to_account:
                raise ValueError("Один из аккаунтов не найден")
            if from_account.balance < amount:
                raise ValueError("Недостаточно средств на счете")

            db_helper.accounts.update_account_balance(from_user, from_account.balance - amount)
            db_helper.accounts.update_account_balance(to_user, to_account.balance + amount)

        try:
            transfer_money(from_user=stan.user, to_user=bob.user, amount=200)

            updated_stan = db_helper.accounts.get_account_by_user(stan.user)
            updated_bob = db_helper.accounts.get_account_by_user(bob.user)
            assert updated_stan.balance == 800
            assert updated_bob.balance == 700

            with pytest.raises(ValueError, match="Недостаточно средств"):
                transfer_money(from_user=stan.user, to_user=bob.user, amount=1000)
        finally:
            db_helper.cleanup_test_data([stan, bob])

    def test_account_to_dict_method(self, db_helper):
        """Тест метода сериализации to_dict для модели счёта."""
        user_name = f"DictUser_{faker.uuid4()}"
        account = db_helper.accounts.create_test_account(user_name, 750)

        try:
            account_dict = account.to_dict()
            assert account_dict == {"user": user_name, "balance": 750}
        finally:
            db_helper.cleanup_test_data([account])
