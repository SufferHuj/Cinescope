import allure
import pytest

from api_models.movie_model import (
    CreateMovieResponse,
    GetMovieResponse,
    GetMoviesResponse,
    MovieData,
    MovieErrorResponse,
    MovieFilterParams,
)


@allure.epic("Cinescope API")
@allure.feature("Movies API")
class TestMovieAPI:
    """Класс тестов для API фильмов."""

    # Тесты для GET /movies
    @pytest.mark.smoke
    def test_get_all_movies(self, common_user):
        """Получение полного списка фильмов без фильтров."""
        response = common_user.api.movies_api.get_movies(expected_status=200)
        movies_response = GetMoviesResponse(**response.json())

        assert isinstance(movies_response.movies, list), "Список фильмов должен быть списком"
        assert movies_response.movies, "Список фильмов не должен быть пустым"

    @pytest.mark.parametrize(
        "min_price, max_price, location, genre_id",
        [
            (1, 10, "MSK", 1),
            (11, 99, "SPB", 2),
            (100, 1000, "MSK", 3),
        ],
        ids=["low_price_msk", "mid_price_spb", "high_price_msk"],
    )
    def test_filter_movies_by_price(self, common_user, min_price, max_price, location, genre_id):
        """Фильтрация фильмов по minPrice, maxPrice, локации и жанру."""
        filter_params = MovieFilterParams(
            minPrice=min_price,
            maxPrice=max_price,
            locations=location,
            genreId=genre_id,
        )

        response = common_user.api.movies_api.get_movies(
            params=filter_params.model_dump(exclude_none=True),
            expected_status=200,
        )
        movies_response = GetMoviesResponse(**response.json())

        for movie in movies_response.movies:
            assert min_price <= movie.price <= max_price, (
                f"Цена фильма {movie.price} (ID: {movie.id}) выходит за пределы диапазона [{min_price}, {max_price}]"
            )
            assert movie.location == location, f"Ожидалась локация {location}, получена {movie.location}"
            assert movie.genreId == genre_id, f"Ожидался жанр {genre_id}, получен {movie.genreId}"

    # ТЕСТЫ ДЛЯ GET /movies/{id}
    def test_get_one_movie_by_id(self, create_movie, common_user):
        """Успешное получение фильма по ID для пользователя USER."""
        response = common_user.api.movies_api.get_movie(create_movie, expected_status=200)
        movie_response = GetMovieResponse(**response.json())

        assert movie_response.id == create_movie, "ID фильма не совпадает с запрошенным"

    # Тесты для POST /movies
    @pytest.mark.smoke
    def test_create_movie_valid_data(self, movie_data, super_admin):
        """Успешное создание фильма с валидными данными (SUPER_ADMIN)."""
        movie_input = MovieData(**movie_data)

        response = super_admin.api.movies_api.create_movie(
            movie_data=movie_input.model_dump(exclude_none=True),
            expected_status=201,
        )
        create_response = CreateMovieResponse(**response.json())

        try:
            assert create_response.id > 0, "ID фильма должен быть положительным"
            assert create_response.name == movie_input.name, "Название фильма не совпадает с отправленным"
            assert create_response.description == movie_input.description, "Описание фильма не совпадает"
            assert create_response.price == movie_input.price, "Цена фильма не совпадает"
            assert create_response.genreId == movie_input.genreId, "ID жанра не совпадает"
        finally:
            super_admin.api.movies_api.delete_movie(create_response.id, expected_status=[200, 404])

    # Тесты для PATCH /movies/{id}
    def test_patch_movie_valid_data(self, create_movie, super_admin):
        """Успешное частичное обновление названия и цены фильма (SUPER_ADMIN)."""
        updated_payload = {
            "name": f"Обновлённый фильм {create_movie}",
            "price": 777,
        }

        patch_response = super_admin.api.movies_api.patch_movie(
            movie_id=create_movie,
            movie_data=updated_payload,
            expected_status=200,
        )
        patched_movie = GetMovieResponse(**patch_response.json())
        assert patched_movie.id == create_movie
        assert patched_movie.name == updated_payload["name"]
        assert patched_movie.price == updated_payload["price"]

        get_response = super_admin.api.movies_api.get_movie(create_movie, expected_status=200)
        fetched_movie = GetMovieResponse(**get_response.json())
        assert fetched_movie.name == updated_payload["name"]
        assert fetched_movie.price == updated_payload["price"]

    # Тест для DELETE /movies/{id}
    def test_delete_movie_success(self, create_movie, super_admin):
        """Успешное удаление фильма с валидным ID и проверка 404 после удаления."""
        movie_id_to_delete = create_movie

        response = super_admin.api.movies_api.delete_movie(
            movie_id=movie_id_to_delete,
            expected_status=200,
        )
        deleted_movie = GetMovieResponse(**response.json())
        assert deleted_movie.id == movie_id_to_delete, "ID удалённого фильма не совпадает"

        super_admin.api.movies_api.get_movie(movie_id=movie_id_to_delete, expected_status=404)

    # НЕГАТИВНЫЕ ТЕСТЫ
    @pytest.mark.negative
    def test_create_movie_with_invalid_user(self, movie_data, common_user):
        """Проверка запрета создания фильма под ролью USER."""
        movie_input = MovieData(**movie_data)

        response = common_user.api.movies_api.create_movie(
            movie_data=movie_input.model_dump(exclude_none=True),
            expected_status=403,
        )
        error_response = MovieErrorResponse(**response.json())

        assert error_response.statusCode == 403, "Код ошибки должен быть 403"
        assert error_response.error == "Forbidden", "Ошибка должна быть 'Forbidden'"

    @pytest.mark.negative
    def test_patch_movie_forbidden_for_common_user(self, create_movie, common_user):
        """Проверка запрета обновления фильма под ролью USER (403 Forbidden)."""
        response = common_user.api.movies_api.patch_movie(
            movie_id=create_movie,
            movie_data={"price": 999},
            expected_status=403,
        )
        error_response = MovieErrorResponse(**response.json())
        assert error_response.statusCode == 403
        assert error_response.error == "Forbidden"

    @pytest.mark.negative
    def test_patch_movie_not_found(self, super_admin):
        """Обновление несуществующего фильма возвращает 404 Not Found."""
        response = super_admin.api.movies_api.patch_movie(
            movie_id=99_999_999,
            movie_data={"price": 500},
            expected_status=404,
        )
        error_response = MovieErrorResponse(**response.json())
        assert error_response.statusCode == 404
        assert error_response.error == "Not Found"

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
    def test_delete_movie_by_user_role(self, general_user, create_movie, expected_code):
        """Проверка прав доступа на удаление фильмов для разных ролей пользователей."""
        general_user.api.movies_api.delete_movie(create_movie, expected_status=expected_code)
