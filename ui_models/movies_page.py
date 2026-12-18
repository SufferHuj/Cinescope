"""Page Objects каталога фильмов (/movies) и карточки фильма (/movies/{id})."""

import re

import allure
from playwright.sync_api import Page, expect

from ui_models.base_page import BasePage


class MoviesPage(BasePage):
    """Модель страницы каталога всех фильмов."""

    PATH = "/movies"

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.location_filter = page.get_by_test_id("movies_filter_location_select")
        self.created_at_filter = page.get_by_test_id("movies_filter_created_at_select")
        self.more_buttons = page.get_by_test_id("more_button")

    @allure.step("Открыть каталог фильмов")
    def open_catalog(self) -> None:
        self.open(self.PATH)
        self.expect_catalog_loaded()

    @allure.step("Проверить загрузку каталога фильмов и фильтров")
    def expect_catalog_loaded(self) -> None:
        self.expect_url(self.PATH)
        expect(self.location_filter).to_be_visible()
        expect(self.more_buttons.first).to_be_visible()

    @allure.step("Открыть карточку фильма с ID={movie_id} из каталога")
    def open_movie_card_from_catalog(self, movie_id: int) -> None:
        card_link = self.page.locator(f"a[href='/movies/{movie_id}']").first
        expect(card_link).to_be_visible()
        card_link.click()
        escaped_base = re.escape(self.base_url)
        expect(self.page).to_have_url(re.compile(rf"^{escaped_base}/movies/{movie_id}/?$"))


class MovieDetailsPage(BasePage):
    """Модель страницы детальной информации о фильме."""

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.buy_ticket_button = page.get_by_test_id("movie_buy_ticket_button")

    @allure.step("Открыть страницу фильма с ID={movie_id}")
    def open_movie(self, movie_id: int) -> None:
        self.open(f"/movies/{movie_id}")

    @allure.step("Проверить отображение названия, описания и цены фильма на карточке")
    def expect_movie_details(self, name: str, description: str, price: int) -> None:
        expect(self.page.get_by_role("heading", name=name)).to_be_visible()
        expect(self.page.get_by_text(description)).to_be_visible()
        expect(self.buy_ticket_button).to_be_visible()
        expect(self.buy_ticket_button).to_contain_text(f"{price} руб.")
