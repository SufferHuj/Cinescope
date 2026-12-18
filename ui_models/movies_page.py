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

        # Триггеры Radix UI Select (<button role="combobox">).
        # Для фильтра жанра React/Radix теряет data-qa-id на корневом Select.Root,
        # поэтому он берётся как второй combobox панели фильтров.
        self.location_combobox = page.locator("button[role='combobox']").filter(has=self.location_filter)
        self.genre_combobox = page.locator("button[role='combobox']").nth(1)
        self.created_at_combobox = page.locator("button[role='combobox']").filter(has=self.created_at_filter)

    @allure.step("Открыть каталог фильмов")
    def open_catalog(self) -> None:
        self.open(self.PATH)
        self.expect_catalog_loaded()

    @allure.step("Проверить загрузку каталога фильмов и фильтров")
    def expect_catalog_loaded(self) -> None:
        escaped_base = re.escape(self.base_url)
        expect(self.page).to_have_url(re.compile(rf"^{escaped_base}{self.PATH}(\?.*)?$"))
        expect(self.location_combobox).to_be_visible()
        expect(self.more_buttons.first).to_be_visible()

    @allure.step("Отфильтровать каталог по локации: {location}")
    def filter_by_location(self, location: str) -> None:
        self.select_combobox_option(self.location_combobox, location)

    @allure.step("Отфильтровать каталог по жанру: {genre_name}")
    def filter_by_genre(self, genre_name: str) -> None:
        self.select_combobox_option(self.genre_combobox, genre_name)

    @allure.step("Отсортировать каталог по дате создания: {order_label}")
    def sort_by_created_at(self, order_label: str) -> None:
        self.select_combobox_option(self.created_at_combobox, order_label)

    @allure.step("Проверить наличие параметра '{param}={value}' в URL каталога")
    def expect_url_query_param(self, param: str, value: str) -> None:
        pattern = re.compile(rf"[?&]{re.escape(param)}={re.escape(value)}(?:&|$)")
        expect(self.page).to_have_url(pattern)

    @allure.step("Проверить, что карточка фильма ID={movie_id} отображается в каталоге")
    def expect_movie_card_visible(self, movie_id: int) -> None:
        card_link = self.page.locator(f"a[href='/movies/{movie_id}']").first
        expect(card_link).to_be_visible()

    @allure.step("Открыть карточку фильма с ID={movie_id} из каталога")
    def open_movie_card_from_catalog(self, movie_id: int) -> None:
        card_link = self.page.locator(f"a[href='/movies/{movie_id}']").first
        expect(card_link).to_be_visible()
        card_link.click()
        escaped_base = re.escape(self.base_url)
        expect(self.page).to_have_url(re.compile(rf"^{escaped_base}/movies/{movie_id}/?$"))


class MovieDetailsPage(BasePage):
    """Модель страницы детальной информации о фильме и работы с отзывами."""

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.buy_ticket_button = page.get_by_test_id("movie_buy_ticket_button")

        # Форма и список отзывов (форма рендерится только для авторизованных пользователей)
        self.review_input = page.get_by_test_id("movie_review_input")
        self.rating_value = page.get_by_test_id("movie_rating_select")
        self.rating_combobox = page.locator("button[role='combobox']").filter(has=self.rating_value)
        self.review_submit_button = page.get_by_test_id("movie_review_submit_button")
        self.review_actions_button = page.get_by_test_id("movie_review_actions_button")
        self.review_edit_button = page.get_by_test_id("movie_review_action_edit_button")
        self.review_delete_button = page.get_by_test_id("movie_review_action_delete_button")
        self.empty_reviews_text = page.get_by_text("Отзывов нет. Оставьте отзыв первым!")

    @allure.step("Открыть страницу фильма с ID={movie_id}")
    def open_movie(self, movie_id: int) -> None:
        self.open(f"/movies/{movie_id}")

    @allure.step("Проверить отображение названия, описания и цены фильма на карточке")
    def expect_movie_details(self, name: str, description: str, price: int) -> None:
        expect(self.page.get_by_role("heading", name=name)).to_be_visible()
        expect(self.page.get_by_text(description)).to_be_visible()
        expect(self.buy_ticket_button).to_be_visible()
        expect(self.buy_ticket_button).to_contain_text(f"{price} руб.")

    @allure.step("Проверить, что форма создания отзыва скрыта для гостя")
    def expect_review_form_hidden(self) -> None:
        expect(self.review_input).to_be_hidden()
        expect(self.review_submit_button).to_be_hidden()

    @allure.step("Оставить отзыв с оценкой {rating}/5")
    def submit_review(self, text: str, rating: int = 5) -> None:
        expect(self.review_input).to_be_visible()
        self.review_input.fill(text)
        self.select_combobox_option(self.rating_combobox, str(rating))
        self.review_submit_button.click()

    @allure.step("Проверить отображение отзыва автора '{author_name}' с текстом и оценкой {rating}/5")
    def expect_review_visible(self, author_name: str, text: str, rating: int) -> None:
        expect(self.page.get_by_text(text, exact=True)).to_be_visible()
        expect(self.page.get_by_text(author_name, exact=True)).to_be_visible()
        expect(self.page.get_by_text(f"{rating}/5").first).to_be_visible()

    @allure.step("Удалить собственный отзыв через меню действий")
    def delete_own_review(self) -> None:
        expect(self.review_actions_button.first).to_be_visible()
        self.review_actions_button.first.click()
        expect(self.review_delete_button).to_be_visible()
        self.review_delete_button.click()

    @allure.step("Перейти к покупке билета со страницы фильма")
    def click_buy_ticket(self) -> None:
        expect(self.buy_ticket_button).to_be_visible()
        self.buy_ticket_button.click()
