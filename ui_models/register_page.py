"""Page Object страницы регистрации (/register) сервиса Cinescope."""

import allure
from playwright.sync_api import Page, expect

from ui_models.base_page import BasePage


class RegisterPage(BasePage):
    """Модель страницы регистрации нового пользователя."""

    PATH = "/register"

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.heading = page.get_by_role("heading", name="Регистрация")
        self.full_name_input = page.get_by_test_id("register_full_name_input")
        self.email_input = page.get_by_test_id("register_email_input")
        self.password_input = page.get_by_test_id("register_password_input")
        self.password_repeat_input = page.get_by_test_id("register_password_repeat_input")
        self.submit_button = page.get_by_test_id("register_submit_button")
        self.login_link = page.get_by_role("link", name="Войти")
        self.confirm_email_notification = page.get_by_text("Подтвердите свою почту")

    @allure.step("Открыть страницу регистрации")
    def open_register(self) -> None:
        self.open(self.PATH)
        expect(self.heading).to_be_visible()

    @allure.step("Заполнить форму регистрации для {email}")
    def fill_form(
        self,
        full_name: str,
        email: str,
        password: str,
        password_repeat: str | None = None,
    ) -> None:
        self.full_name_input.fill(full_name)
        self.email_input.fill(email)
        self.password_input.fill(password)
        self.password_repeat_input.fill(password_repeat if password_repeat is not None else password)

    @allure.step("Отправить форму регистрации для {email}")
    def register(
        self,
        full_name: str,
        email: str,
        password: str,
        password_repeat: str | None = None,
    ) -> None:
        self.fill_form(
            full_name=full_name,
            email=email,
            password=password,
            password_repeat=password_repeat,
        )
        self.submit_button.click()

    @allure.step("Проверить уведомление о необходимости подтверждения почты")
    def expect_email_confirmation_visible(self) -> None:
        expect(self.confirm_email_notification).to_be_visible()

    @allure.step("Перейти со страницы регистрации на страницу входа")
    def go_to_login(self) -> None:
        self.login_link.click()
