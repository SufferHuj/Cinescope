import allure
import pytest
from sqlalchemy.exc import IntegrityError

from utils.generators import faker, generate_user_data


@allure.epic("Cinescope Database")
@allure.feature("Users Table")
class TestDBUsers:
    @pytest.mark.smoke
    def test_user_crud_operations(self, db):
        """Поиск пользователя по ID и email."""
        user_data = generate_user_data()
        created_user = db.users.create(user_data)

        assert created_user.id is not None
        assert created_user.email == user_data["email"]

        retrieved_user = db.users.get_by_id(created_user.id)
        assert retrieved_user is not None
        assert retrieved_user.email == user_data["email"]

        user_by_email = db.users.get_by_email(created_user.email)
        assert user_by_email is not None
        assert user_by_email.id == created_user.id

        assert db.users.exists_by_email(created_user.email)

        fake_user_id = str(faker.uuid4())
        assert db.users.get_by_id(fake_user_id) is None

        fake_email = f"nonexistent_{faker.uuid4()}@example.com"
        assert db.users.get_by_email(fake_email) is None

    def test_user_count_methods(self, db):
        """Подсчёт пользователей при параллельном запуске."""
        user_data = generate_user_data()
        created_user = db.users.create(user_data)

        current_users_count = db.users.count()
        assert isinstance(current_users_count, int)
        assert current_users_count >= 1
        assert db.users.exists_by_email(created_user.email)

        db.users.delete(created_user)
        assert not db.users.exists_by_email(created_user.email)

    def test_multiple_users_operations(self, db):
        """Независимость ролей и статусов разных пользователей."""
        user_data_1 = generate_user_data()
        user_data_1["verified"] = True

        user_data_2 = generate_user_data()
        user_data_2["verified"] = False
        user_data_2["banned"] = True

        user_data_3 = generate_user_data()
        user_data_3["roles"] = "{ADMIN}"

        user1 = db.users.create(user_data_1)
        user2 = db.users.create(user_data_2)
        user3 = db.users.create(user_data_3)

        assert len({user1.email, user2.email, user3.email}) == 3
        assert user1.verified is True
        assert user2.verified is False
        assert user2.banned is True
        assert user3.roles == "{ADMIN}"

        assert db.users.get_by_email(user1.email).id == user1.id
        assert db.users.get_by_email(user2.email).id == user2.id
        assert db.users.get_by_email(user3.email).id == user3.id

    def test_user_email_uniqueness(self, db):
        """Ограничение UNIQUE для users.email."""
        user_data_1 = generate_user_data()
        user1 = db.users.create(user_data_1)

        duplicate_user_data = generate_user_data()
        duplicate_user_data["email"] = user1.email

        with pytest.raises(IntegrityError), db.session.begin_nested():
            db.users.create(duplicate_user_data)
