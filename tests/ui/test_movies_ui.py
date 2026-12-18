"""UI-тесты каталога и карточки фильма сервиса Cinescope (Page Object Model)."""

from typing import Any

import allure
import pytest
from playwright.sync_api import Page, expect

from entities.user import User
from ui_models import BasePage, MovieDetailsPage, MoviesPage

pytestmark = pytest.mark.ui


@allure.epic("Cinescope UI")
@allure.feature("Movies Catalog & Details")
class TestMoviesUI:
    """UI-сценарии просмотра каталога фильмов и детальной страницы фильма."""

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
