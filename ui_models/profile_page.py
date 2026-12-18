"""Page Object личного кабинета пользователя (/profile)."""

import allure
from playwright.sync_api import Page, expect

from ui_models.base_page import BasePage


class ProfilePage(BasePage):
    """Модель страницы профиля и истории платежей пользователя."""

    PATH = "/profile"

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.heading = page.get_by_role("heading", name="Профиль")
        self.payments_heading = page.get_by_role("heading", name="Платежи")
        self.logout_button = page.get_by_test_id("logout_button")
        self.empty_payments_text = page.get_by_text("Вы еще не оплатили ни один билет")

    @allure.step("Открыть страницу профиля")
    def open_profile(self) -> None:
        self.open(self.PATH)
        expect(self.heading).to_be_visible()

    @allure.step("Проверить отображение данных пользователя {email} в профиле")
    def expect_user_info(self, *, user_id: str, full_name: str, email: str, role: str = "USER") -> None:
        expect(self.heading).to_be_visible()
        expect(self.page.get_by_text(user_id)).to_be_visible()
        expect(self.page.get_by_text(full_name)).to_be_visible()
        expect(self.page.get_by_text(email)).to_be_visible()
        expect(self.page.get_by_text(role)).to_be_visible()

    @allure.step("Проверить отсутствие платежей в профиле нового пользователя")
    def expect_no_payments(self) -> None:
        expect(self.payments_heading).to_be_visible()
        expect(self.empty_payments_text).to_be_visible()

    @allure.step("Проверить наличие платежа по фильму ID={movie_id} со статусом {status} в таблице профиля")
    def expect_payment_row(self, *, movie_id: int, amount: int, status: str = "SUCCESS") -> None:
        expect(self.payments_heading).to_be_visible()
        row = self.page.locator("tr").filter(has_text=str(movie_id)).first
        expect(row).to_be_visible()
        expect(row).to_contain_text(str(amount))
        expect(row).to_contain_text(status)
