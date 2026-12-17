import allure
import pytest

from api.api_manager import ApiManager
from api_models.auth_model import ErrorResponse, LoginUserResponse, RegisterUserResponse
from entities.user import User
from utils.data_generator import DataGenerator


@allure.epic("Cinescope API")
@allure.feature("Auth API")
class TestAuthAPI:
    """Класс тестов для API аутентификации."""

    def test_register_user(self, api_manager: ApiManager, super_admin: User, test_user):
        """Тест на регистрацию пользователя."""
        response = api_manager.auth_api.register_user(test_user)
        response_data = RegisterUserResponse(**response.json())

        try:
            assert response_data.email == test_user.email, "Email не совпадает"
            assert response_data.fullName == test_user.fullName, "Имя не совпадает"
            assert response_data.roles == test_user.roles, "Роли не совпадают"
            assert response_data.verified is not None, "Статус верификации отсутствует в ответе"
            assert response_data.createdAt is not None, "Дата создания пользователя отсутствует в ответе"
        finally:
            super_admin.api.user_api.clean_up_user(response_data.id)

    @pytest.mark.smoke
    def test_register_and_login_user(self, api_manager: ApiManager, registered_user):
        """Тест на регистрацию и авторизацию пользователя."""
        login_data = {
            "email": registered_user["email"],
            "password": registered_user["password"],
        }

        response = api_manager.auth_api.login_user(login_data, expected_status=[200, 201])
        response_data = LoginUserResponse(**response.json())

        assert response_data.user.email == registered_user["email"], "Email не совпадает"
        assert response_data.user.fullName == registered_user["fullName"], "Имя не совпадает"
        assert response_data.user.roles == registered_user["roles"], "Роли не совпадают"
        assert response_data.accessToken, "Токен доступа отсутствует в ответе"
        assert response_data.refreshToken, "Токен обновления отсутствует в ответе"

    # НЕГАТИВНЫЕ ПРОВЕРКИ

    @pytest.mark.negative
    def test_login_with_invalid_password(self, api_manager: ApiManager, registered_user):
        """Проверка авторизации с невалидным паролем."""
        login_data = {
            "email": registered_user["email"],
            "password": DataGenerator.generation_random_password(),
        }

        response = api_manager.auth_api.login_user(login_data, expected_status=401)
        error_data = ErrorResponse(**response.json())

        assert error_data.error is not None, "Сообщение об ошибке отсутствует в ответе"
        assert "Unauthorized" in error_data.error, "Сообщение об ошибке некорректное"

    @pytest.mark.negative
    def test_login_with_invalid_login(self, api_manager: ApiManager, registered_user):
        """Проверка авторизации с несуществующим email."""
        login_data = {
            "email": DataGenerator.generation_random_email(),
            "password": registered_user["password"],
        }

        response = api_manager.auth_api.login_user(login_data, expected_status=401)
        error_data = ErrorResponse(**response.json())

        assert error_data.error is not None, "Сообщение об ошибке отсутствует в ответе"
        assert "Unauthorized" in error_data.error, "Сообщение об ошибке некорректное"

    @pytest.mark.negative
    def test_login_without_body(self, api_manager: ApiManager):
        """Проверка авторизации с пустым телом запроса."""
        response = api_manager.auth_api.login_user({}, expected_status=401)
        error_data = ErrorResponse(**response.json())

        assert error_data.error is not None, "Сообщение об ошибке отсутствует в ответе"
        assert "Unauthorized" in error_data.error, "Сообщение об ошибке некорректное"

    @pytest.mark.negative
    def test_register_duplicate_email(self, api_manager: ApiManager, registered_user):
        """Попытка повторной регистрации на уже занятый email возвращает 409 Conflict."""
        password = DataGenerator.generation_random_password()
        duplicate_payload = {
            "email": registered_user["email"],
            "fullName": DataGenerator.generation_random_name(),
            "password": password,
            "passwordRepeat": password,
        }

        response = api_manager.auth_api.register_user(duplicate_payload, expected_status=409)
        error_data = ErrorResponse(**response.json())

        assert error_data.statusCode == 409
        assert error_data.error == "Conflict"

    @pytest.mark.negative
    def test_register_password_mismatch(self, api_manager: ApiManager):
        """Регистрация с несовпадающими password и passwordRepeat возвращает 400 Bad Request."""
        password = DataGenerator.generation_random_password()
        payload = {
            "email": DataGenerator.generation_random_email(),
            "fullName": DataGenerator.generation_random_name(),
            "password": password,
            "passwordRepeat": f"{password}!",
        }

        response = api_manager.auth_api.register_user(payload, expected_status=400)
        error_data = ErrorResponse(**response.json())

        assert error_data.statusCode == 400
        assert error_data.error == "Bad Request"

    @pytest.mark.negative
    def test_register_weak_password(self, api_manager: ApiManager):
        """Регистрация со слабым паролем (<8 символов, без заглавной буквы) возвращает 400 Bad Request."""
        payload = {
            "email": DataGenerator.generation_random_email(),
            "fullName": DataGenerator.generation_random_name(),
            "password": "123",
            "passwordRepeat": "123",
        }

        response = api_manager.auth_api.register_user(payload, expected_status=400)
        error_data = ErrorResponse(**response.json())

        assert error_data.statusCode == 400
        assert error_data.error == "Bad Request"
