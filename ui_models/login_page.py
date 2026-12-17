"""Page Object страницы входа (/login) сервиса Cinescope."""

import allure
from playwright.sync_api import Page, expect

from ui_models.base_page import BasePage


class LoginPage(BasePage):
    """Модель страницы авторизации пользователя."""

    PATH = "/login"

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.heading = page.get_by_role("heading", name="Войти")
        self.email_input = page.get_by_test_id("login_email_input")
        self.password_input = page.get_by_test_id("login_password_input")
        self.submit_button = page.get_by_test_id("login_submit_button")
        self.register_link = page.get_by_role("link", name="Зарегистрироваться")

    @allure.step("Открыть страницу входа")
    def open_login(self) -> None:
        self.open(self.PATH)
        expect(self.heading).to_be_visible()

    @allure.step("Заполнить форму входа для {email}")
    def fill_credentials(self, email: str, password: str) -> None:
        self.email_input.fill(email)
        self.password_input.fill(password)

    @allure.step("Войти в систему пользователем {email}")
    def login(self, email: str, password: str) -> None:
        self.fill_credentials(email=email, password=password)
        self.submit_button.click()

    @allure.step("Перейти со страницы входа на страницу регистрации")
    def go_to_register(self) -> None:
        self.register_link.click()

    @allure.step("Проверить, что открыта страница входа")
    def expect_on_login_page(self) -> None:
        self.expect_url(self.PATH)
        expect(self.heading).to_be_visible()
