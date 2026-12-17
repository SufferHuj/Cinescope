import allure
import pytest
from sqlalchemy.exc import IntegrityError

from utils.data_generator import DataGenerator, faker


@allure.epic("Cinescope Database")
@allure.feature("Users Table")
class TestDBUsers:
    """Тесты для работы с таблицей пользователей (users) в PostgreSQL."""

    @pytest.mark.smoke
    def test_user_crud_operations(self, db_helper):
        """Тест базовых CRUD операций с пользователями."""
        user_data = DataGenerator.generate_user_data()
        created_user = db_helper.users.create_test_user(user_data)

        try:
            assert created_user.id is not None
            assert created_user.email == user_data["email"]

            retrieved_user = db_helper.users.get_user_by_id(created_user.id)
            assert retrieved_user is not None
            assert retrieved_user.email == user_data["email"]

            user_by_email = db_helper.users.get_user_by_email(created_user.email)
            assert user_by_email is not None
            assert user_by_email.id == created_user.id

            assert db_helper.users.user_exists_by_email(created_user.email)

            fake_user_id = str(faker.uuid4())
            assert db_helper.users.get_user_by_id(fake_user_id) is None

            fake_email = f"nonexistent_{faker.uuid4()}@example.com"
            assert db_helper.users.get_user_by_email(fake_email) is None
        finally:
            db_helper.cleanup_test_data([created_user])

    def test_user_count_methods(self, db_helper):
        """Параллельно-безопасная проверка метода подсчёта и удаления пользователя."""
        user_data = DataGenerator.generate_user_data()
        created_user = db_helper.users.create_test_user(user_data)

        try:
            current_users_count = db_helper.get_total_users_count()
            assert isinstance(current_users_count, int)
            assert current_users_count >= 1
            assert db_helper.users.user_exists_by_email(created_user.email)
        finally:
            db_helper.cleanup_test_data([created_user])

        assert not db_helper.users.user_exists_by_email(created_user.email)

    def test_multiple_users_operations(self, db_helper):
        """Тест операций с несколькими пользователями с разными атрибутами."""
        user_data_1 = DataGenerator.generate_user_data()
        user_data_1["verified"] = True

        user_data_2 = DataGenerator.generate_user_data()
        user_data_2["verified"] = False
        user_data_2["banned"] = True

        user_data_3 = DataGenerator.generate_user_data()
        user_data_3["roles"] = "{ADMIN}"

        user1 = db_helper.users.create_test_user(user_data_1)
        user2 = db_helper.users.create_test_user(user_data_2)
        user3 = db_helper.users.create_test_user(user_data_3)

        try:
            assert len({user1.email, user2.email, user3.email}) == 3
            assert user1.verified is True
            assert user2.verified is False
            assert user2.banned is True
            assert user3.roles == "{ADMIN}"

            assert db_helper.users.get_user_by_email(user1.email).id == user1.id
            assert db_helper.users.get_user_by_email(user2.email).id == user2.id
            assert db_helper.users.get_user_by_email(user3.email).id == user3.id
        finally:
            db_helper.cleanup_test_data([user1, user2, user3])

    def test_user_email_uniqueness(self, db_helper):
        """Строгая проверка ограничения UNIQUE на колонку users.email."""
        user_data_1 = DataGenerator.generate_user_data()
        user1 = db_helper.users.create_test_user(user_data_1)

        try:
            duplicate_user_data = DataGenerator.generate_user_data()
            duplicate_user_data["email"] = user1.email

            with pytest.raises(IntegrityError):
                db_helper.users.create_test_user(duplicate_user_data)

            db_helper.db_session.rollback()
        finally:
            db_helper.cleanup_test_data([user1])
