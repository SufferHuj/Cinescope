import random

import allure
import pytest

from api.api_manager import ApiManager
from api_models.auth_model import ErrorResponse
from api_models.genre_model import CreateGenreResponse, GetGenreResponse


@allure.epic("Cinescope API")
@allure.feature("Genres API")
class TestGenresAPI:
    """Тесты для API жанров с проверкой CRUD операций и прав доступа."""

    # ТЕСТЫ ДЛЯ GET /genres
    @pytest.mark.smoke
    def test_get_all_genres_success(self, api_manager: ApiManager):
        """Успешное получение списка всех жанров (PUBLIC доступ)."""
        response = api_manager.genres_api.get_genres(expected_status=200)
        response_data = response.json()

        assert isinstance(response_data, list), "Ответ должен быть списком жанров"
        assert response_data, "Список жанров не должен быть пустым"

        for genre_raw in response_data:
            genre_item = GetGenreResponse(**genre_raw)
            assert genre_item.id > 0, "ID жанра должен быть положительным"
            assert isinstance(genre_item.name, str), "Название жанра должно быть строкой"

    # ТЕСТЫ ДЛЯ POST /genres
    def test_create_genre_success(self, genre_data, super_admin):
        """Успешное создание нового жанра с ролью SUPER_ADMIN."""
        response = super_admin.api.genres_api.create_genre(
            genre_data=genre_data,
            expected_status=201,
        )
        created_genre = CreateGenreResponse(**response.json())

        try:
            assert created_genre.id > 0, "ID должен быть положительным"
            assert created_genre.name == genre_data["name"], "Название жанра не совпадает с отправленным"
        finally:
            super_admin.api.genres_api.delete_genre_by_id(created_genre.id, expected_status=[200, 404])

    # ТЕСТЫ ДЛЯ DELETE /genres/{id}
    def test_delete_genre_success(self, super_admin, created_genre):
        """Успешное удаление жанра с ролью SUPER_ADMIN."""
        genre_id = created_genre["id"]

        super_admin.api.genres_api.delete_genre_by_id(genre_id, expected_status=200)
        super_admin.api.genres_api.get_genre_by_id(genre_id, expected_status=404)

    # ТЕСТЫ ДЛЯ GET /genres/{id}
    def test_get_genre_by_id_success(self, api_manager: ApiManager, created_genre):
        """Успешное получение жанра по ID без авторизации (PUBLIC доступ)."""
        genre_id = created_genre["id"]

        response = api_manager.genres_api.get_genre_by_id(genre_id, expected_status=200)
        retrieved_genre = GetGenreResponse(**response.json())

        assert retrieved_genre.id == genre_id, "ID жанра не совпадает"
        assert retrieved_genre.name == created_genre["name"], "Название жанра не совпадает"

    # НЕГАТИВНЫЕ ТЕСТЫ
    # ТЕСТЫ ДЛЯ POST /genres
    @pytest.mark.negative
    def test_create_genre_invalid_user_role(self, common_user, genre_data):
        """Проверка запрета создания жанра с ролью USER."""
        response = common_user.api.genres_api.create_genre(
            genre_data=genre_data,
            expected_status=403,
        )
        error_data = ErrorResponse(**response.json())
        assert error_data.error == "Forbidden"

    @pytest.mark.negative
    def test_create_genre_without_auth(self, genre_data, api_manager: ApiManager):
        """Проверка запрета создания жанра без авторизации."""
        response = api_manager.genres_api.create_genre(
            genre_data=genre_data,
            expected_status=401,
        )
        error_data = ErrorResponse(**response.json())
        assert error_data.message == "Unauthorized", "В ответе отсутствует причина ошибки"

    @pytest.mark.negative
    @pytest.mark.xfail(
        strict=True,
        reason=(
            "BUG-04: POST /genres не валидирует пустое поле name "
            "(возвращает 409 Conflict из-за существующей пустой записи вместо 400 Bad Request)"
        ),
    )
    def test_create_genre_empty_name(self, super_admin):
        """Проверка отклонения создания жанра с пустым названием (400 Bad Request)."""
        response = super_admin.api.genres_api.create_genre(
            genre_data={"name": ""},
            expected_status=400,
        )
        error_data = ErrorResponse(**response.json())
        assert error_data.error == "Bad Request"

    @pytest.mark.negative
    def test_create_genre_without_name(self, super_admin):
        """Проверка создания жанра фильма без поля name."""
        response = super_admin.api.genres_api.create_genre(
            genre_data={},
            expected_status=400,
        )
        error_data = ErrorResponse(**response.json())
        assert error_data.message is not None, "В ответе отсутствует поле message"
        assert error_data.error == "Bad Request"

    # ТЕСТЫ ДЛЯ DELETE /genres/{id}
    @pytest.mark.negative
    @pytest.mark.parametrize(
        "general_user,expected_code",
        [
            ("super_admin", 200),
            ("admin", 403),
            ("common_user", 403),
        ],
        indirect=["general_user"],
        ids=["super_admin", "admin", "common_user"],
    )
    def test_delete_genre_permissions_by_user_role(self, general_user, created_genre, expected_code):
        """Проверка прав доступа на удаление жанров для разных ролей пользователей."""
        general_user.api.genres_api.delete_genre_by_id(
            created_genre["id"],
            expected_status=expected_code,
        )

    @pytest.mark.negative
    def test_delete_genre_invalid_id(self, super_admin):
        """Проверка удаления жанра с несуществующим ID."""
        invalid_genre_id = random.randint(100000, 999999)
        super_admin.api.genres_api.delete_genre_by_id(invalid_genre_id, expected_status=404)

    # ТЕСТЫ ДЛЯ GET /genres/{id}
    @pytest.mark.negative
    def test_get_genre_by_invalid_id(self, api_manager: ApiManager):
        """Проверка получения жанра по несуществующему ID."""
        invalid_genre_id = random.randint(100000, 999999)
        api_manager.genres_api.get_genre_by_id(invalid_genre_id, expected_status=404)
