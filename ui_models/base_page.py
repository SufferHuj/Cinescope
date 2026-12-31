"""Базовый Page Object для веб-интерфейса Cinescope."""

import re

import allure
from playwright.sync_api import Locator, Page, expect

from config import settings


class BasePage:
    """Общие элементы навигации и базовые действия для всех страниц Cinescope."""

    PATH: str = "/"

    def __init__(self, page: Page) -> None:
        self.page = page
        self.base_url = settings.ui_base_url.rstrip("/")

        # Навигационная панель (header)
        self.home_link = page.get_by_role("link", name="Cinescope")
        self.all_movies_link = page.get_by_role("link", name="Все фильмы")
        self.login_nav_button = page.get_by_test_id("login_page_button")
        self.profile_nav_button = page.get_by_test_id("profile_page_button")

    @allure.step("Открыть страницу {path}")
    def open(self, path: str | None = None) -> None:
        target_path = path if path is not None else self.PATH
        self.page.goto(f"{self.base_url}{target_path}")

    @allure.step("Проверить текущий URL страницы: {expected_path}")
    def expect_url(self, expected_path: str) -> None:
        escaped_base = re.escape(self.base_url)
        pattern = re.compile(rf"^{escaped_base}{expected_path}/?$")
        expect(self.page).to_have_url(pattern)

    @allure.step("Проверить, что пользователь авторизован (кнопка 'Профиль' в шапке)")
    def expect_authenticated(self) -> None:
        expect(self.profile_nav_button).to_be_visible()

    @allure.step("Проверить, что пользователь не авторизован ('Профиль' отсутствует в шапке)")
    def expect_guest(self) -> None:
        expect(self.profile_nav_button).to_be_hidden()

    @allure.step("Перейти в каталог 'Все фильмы' через шапку сайта")
    def go_to_all_movies(self) -> None:
        self.all_movies_link.click()

    @allure.step("Перейти на страницу профиля через шапку сайта")
    def go_to_profile(self) -> None:
        expect(self.profile_nav_button).to_be_visible()
        self.profile_nav_button.click()

    @allure.step("Выбрать опцию '{option_text}' в выпадающем списке Radix Select")
    def select_combobox_option(self, combobox: Locator, option_text: str) -> None:
        expect(combobox).to_be_visible()
        combobox.click()
        option = self.page.get_by_role("option", name=option_text, exact=True)
        expect(option).to_be_visible()
        option.click()
