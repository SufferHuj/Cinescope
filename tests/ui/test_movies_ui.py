"""UI и UI↔API E2E-тесты каталога, фильтров, карточки фильма и отзывов Cinescope."""

from typing import Any

import allure
import pytest
from playwright.sync_api import Page, expect

from entities.user import User
from ui_models import BasePage, MovieDetailsPage, MoviesPage

pytestmark = pytest.mark.ui


@allure.epic("Cinescope UI")
@allure.feature("Movies Catalog, Filters & Reviews")
class TestMoviesUI:
    """UI-сценарии просмотра каталога, фильтрации фильмов и управления отзывами."""

    @allure.story("Переход в каталог и открытие карточки фильма")
    @pytest.mark.smoke
    def test_ui_movies_catalog_navigation_and_card_details(self, page: Page, create_movie: int):
        """Переход с главной в каталог 'Все фильмы' и открытие карточки изолированного тестового фильма."""
        home_page = BasePage(page)
        movies_page = MoviesPage(page)
        details_page = MovieDetailsPage(page)

        home_page.open("/")
        home_page.go_to_all_movies()
        movies_page.expect_catalog_loaded()

        movies_page.open_movie_card_from_catalog(create_movie)
        expect(details_page.buy_ticket_button).to_be_visible()

    @allure.story("Отображение данных созданного через API фильма на UI")
    @pytest.mark.e2e
    def test_ui_created_movie_details_page_renders_accurate_info(
        self,
        page: Page,
        super_admin: User,
        movie_data: dict[str, Any],
    ):
        """Созданный через API фильм корректно отображает название, описание и цену на странице /movies/{id}."""
        created = super_admin.api.movies_api.create_movie(movie_data, expected_status=201).json()
        movie_id = created["id"]

        try:
            details_page = MovieDetailsPage(page)
            details_page.open_movie(movie_id)
            details_page.expect_movie_details(
                name=movie_data["name"],
                description=movie_data["description"],
                price=movie_data["price"],
            )
        finally:
            super_admin.api.movies_api.delete_movie(movie_id, expected_status=[200, 404])

    @allure.story("Фильтрация и сортировка каталога фильмов (Radix Select)")
    @pytest.mark.e2e
    def test_ui_catalog_filters_update_url_and_display_matching_movie(
        self,
        page: Page,
        super_admin: User,
        movie_data: dict[str, Any],
    ):
        """Фильтры локации, жанра и сортировки обновляют query-параметры URL и отображают подходящий фильм."""
        movie_data["location"] = "SPB"
        movie_data["genreId"] = 3  # Фантастика
        movie_data["published"] = True
        created = super_admin.api.movies_api.create_movie(movie_data, expected_status=201).json()
        movie_id = created["id"]

        try:
            movies_page = MoviesPage(page)
            movies_page.open_catalog()

            movies_page.filter_by_location("SPB")
            movies_page.expect_url_query_param("locations", "SPB")

            movies_page.filter_by_genre("Фантастика")
            movies_page.expect_url_query_param("genreId", "3")

            movies_page.sort_by_created_at("Новые")
            movies_page.expect_url_query_param("createdAt", "desc")

            movies_page.expect_movie_card_visible(movie_id)
        finally:
            super_admin.api.movies_api.delete_movie(movie_id, expected_status=[200, 404])

    @allure.story("Ограничение формы отзыва для неавторизованного гостя")
    def test_ui_guest_does_not_see_review_creation_form(self, page: Page, create_movie: int):
        """Гость на странице фильма видит заглушку отсутствия отзывов и не видит форму отправки отзыва."""
        details_page = MovieDetailsPage(page)
        details_page.open_movie(create_movie)

        details_page.expect_guest()
        expect(details_page.empty_reviews_text).to_be_visible()
        details_page.expect_review_form_hidden()

    @allure.story("Сквозной цикл создания и удаления отзыва на UI с верификацией через API")
    @pytest.mark.e2e
    def test_ui_authenticated_user_creates_and_deletes_review_e2e(
        self,
        authenticated_page: Page,
        common_user: User,
        create_movie: int,
    ):
        """Авторизованный через API пользователь создаёт отзыв в UI, проверяет его в API и удаляет через UI."""
        details_page = MovieDetailsPage(authenticated_page)
        login_payload = common_user.api.auth_api.login_payload
        assert login_payload is not None
        author_full_name: str = login_payload["user"]["fullName"]
        review_text = "Отличная режиссура и визуальный ряд, рекомендую к просмотру!"

        details_page.open_movie(create_movie)
        details_page.expect_authenticated()

        # 1. Создание отзыва через UI
        details_page.submit_review(text=review_text, rating=4)
        details_page.expect_review_visible(author_name=author_full_name, text=review_text, rating=4)

        # 2. Верификация сохранения отзыва на бэкенде через Reviews API
        api_reviews = common_user.api.reviews_api.get_movie_reviews(create_movie, expected_status=200).json()
        assert len(api_reviews) == 1
        assert api_reviews[0]["text"] == review_text
        assert api_reviews[0]["rating"] == 4
        assert api_reviews[0]["userId"] == common_user.id

        # 3. Удаление собственного отзыва через UI-меню и проверка очистки в API
        details_page.delete_own_review()
        expect(details_page.empty_reviews_text).to_be_visible()

        reviews_after_delete = common_user.api.reviews_api.get_movie_reviews(create_movie, expected_status=200).json()
        assert reviews_after_delete == []
