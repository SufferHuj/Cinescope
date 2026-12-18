import allure
import pytest

from api_models.auth_model import ErrorResponse
from api_models.user_model import (
    CreateUserResponse,
    GetUserResponse,
    GetUsersResponse,
    UpdateUserResponse,
)
from utils.data_generator import DataGenerator


@allure.epic("Cinescope API")
@allure.feature("User API")
class TestUserAPI:
    """Класс тестов для API пользователей."""

    def test_create_user(self, super_admin, creation_user_data):
        """Успешное создание пользователя."""
        response = super_admin.api.user_api.create_user(creation_user_data)
        response_data = CreateUserResponse(**response.json())

        try:
            assert response_data.id, "ID должен быть не пустым"
            assert response_data.email == creation_user_data["email"], "Email не совпадает"
            assert response_data.fullName == creation_user_data["fullName"], "Имя не совпадает"
            assert response_data.roles == creation_user_data["roles"], "Роли не совпадают"
            assert response_data.verified is True, "Пользователь должен быть верифицирован"
        finally:
            super_admin.api.user_api.clean_up_user(response_data.id)

    def test_patch_update_user(self, super_admin, creation_user_data):
        """Обновление роли пользователя через PATCH."""
        created_user_response = super_admin.api.user_api.create_user(creation_user_data)
        created_user_data = CreateUserResponse(**created_user_response.json())

        try:
            updated_patch_response = super_admin.api.user_api.patch_user(
                created_user_data.id,
                user_data={"roles": ["ADMIN"]},
            )
            updated_patch_data = UpdateUserResponse(**updated_patch_response.json())

            assert updated_patch_data.roles == ["ADMIN"], "Роли не обновились корректно"
        finally:
            super_admin.api.user_api.clean_up_user(created_user_data.id)

    def test_get_user_by_locator(self, super_admin, creation_user_data):
        """Получение пользователя по ID и email."""
        created_user_response = super_admin.api.user_api.create_user(creation_user_data)
        created_user_data = CreateUserResponse(**created_user_response.json())

        try:
            get_user_response = super_admin.api.user_api.get_user(created_user_data.id)
            get_user_data = GetUserResponse(**get_user_response.json())

            assert get_user_data.id == created_user_data.id, "ID не совпадает"
            assert get_user_data.email == created_user_data.email, "Email не совпадает"
            assert get_user_data.fullName == created_user_data.fullName, "Имя не совпадает"
            assert get_user_data.roles == created_user_data.roles, "Роли не совпадают"
            assert get_user_data.verified == created_user_data.verified, "Статус верификации не совпадает"
        finally:
            super_admin.api.user_api.clean_up_user(created_user_data.id)

    @pytest.mark.smoke
    def test_get_users_success(self, super_admin):
        """Успешное получение списка пользователей."""
        response = super_admin.api.user_api.get_users()
        users_data = GetUsersResponse(**response.json())

        assert users_data.users, "Список пользователей не должен быть пустым"
        first_user = users_data.users[0]
        assert first_user.id, "У пользователя должен быть ID"
        assert first_user.email, "У пользователя должен быть email"

    def test_get_users_pagination(self, super_admin):
        """Проверка пагинации при получении списка пользователей."""
        response = super_admin.api.user_api.get_users(page=1, page_size=5)
        users_data = GetUsersResponse(**response.json())

        assert users_data.page == 1
        assert users_data.pageSize == 5
        assert len(users_data.users) <= 5
        assert users_data.count >= len(users_data.users)

    # НЕГАТИВНЫЕ ТЕСТЫ
    @pytest.mark.negative
    def test_get_user_by_id_common_user(self, common_user):
        """Запрет получения данных пользователя для роли USER (403 Forbidden)."""
        response = common_user.api.user_api.get_user(common_user.email, expected_status=403)
        error_data = ErrorResponse(**response.json())

        assert error_data.error == "Forbidden", "Ошибка должна быть 'Forbidden'"
        assert error_data.message == "Forbidden resource", "Сообщение должно быть 'Forbidden resource'"

    @pytest.mark.negative
    @pytest.mark.parametrize(
        "kwargs,expected_status",
        [
            ({"page_size": -1}, 400),
            ({"page": -1}, 400),
            pytest.param(
                {"roles": ["INVALID_ROLE"]},
                400,
                marks=pytest.mark.xfail(
                    strict=True,
                    reason=(
                        "BUG-06: GET /user падает с 500 Internal Server Error "
                        "при невалидном значении фильтра roles вместо 400 Bad Request"
                    ),
                ),
            ),
            pytest.param(
                {"created_at": "invalid_sort"},
                400,
                marks=pytest.mark.xfail(
                    strict=True,
                    reason=(
                        "BUG-06: GET /user падает с 500 Internal Server Error "
                        "при невалидном параметре сортировки createdAt вместо 400 Bad Request"
                    ),
                ),
            ),
        ],
        ids=["negative_page_size", "negative_page", "invalid_role", "invalid_created_at"],
    )
    def test_get_users_invalid_params(self, super_admin, kwargs, expected_status):
        """Невалидные параметры фильтрации при получении списка пользователей."""
        response = super_admin.api.user_api.get_users(expected_status=expected_status, **kwargs)
        error_data = ErrorResponse(**response.json())
        assert error_data.error or error_data.message or error_data.statusCode, (
            "Ответ должен содержать информацию об ошибке"
        )

    @pytest.mark.negative
    @pytest.mark.xfail(
        strict=True,
        reason="BUG-01: GET /user/{uuid} для несуществующего пользователя возвращает 200 {} вместо 404 Not Found",
    )
    def test_get_user_not_found(self, super_admin):
        """Запрос несуществующего пользователя по UUID должен возвращать 404 Not Found."""
        non_existent_id = DataGenerator.generation_random_uuid()

        response = super_admin.api.user_api.get_user(non_existent_id, expected_status=404)
        error_data = ErrorResponse(**response.json())
        assert error_data.statusCode == 404
