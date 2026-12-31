"""Page Object страницы покупки билета (/payment?movieId=<id>)."""

import re

import allure
from playwright.sync_api import Page, expect

from ui_models.base_page import BasePage


class PaymentPage(BasePage):
    """Модель страницы оплаты билетов на фильм."""

    PATH = "/payment"

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.heading = page.get_by_text("Покупка билета")
        self.amount_input = page.get_by_test_id("payment_amount_input")
        self.card_number_input = page.get_by_test_id("payment_card_number_input")
        self.card_holder_input = page.get_by_test_id("payment_card_holder_input")
        self.month_combobox = page.locator("button#month[role='combobox']")
        self.year_combobox = page.locator("button#year[role='combobox']")
        self.card_cvc_input = page.get_by_test_id("payment_card_cvc_input")
        self.submit_button = page.get_by_test_id("payment_submit_button")

        self.success_message = page.get_by_text("Спасибо за покупку")
        self.back_home_link = page.get_by_role("link", name="Вернуться на главную")

    @allure.step("Открыть страницу оплаты билета для фильма ID={movie_id}")
    def open_payment(self, movie_id: int) -> None:
        self.open(f"{self.PATH}?movieId={movie_id}")
        self.expect_on_payment_page(movie_id)

    @allure.step("Проверить загрузку страницы оплаты фильма ID={movie_id}")
    def expect_on_payment_page(self, movie_id: int) -> None:
        escaped_base = re.escape(self.base_url)
        expect(self.page).to_have_url(re.compile(rf"^{escaped_base}/payment\?movieId={movie_id}$"))
        expect(self.heading).to_be_visible()
        expect(self.submit_button).to_be_visible()

    @allure.step("Заполнить форму оплаты ({amount} бил., срок {month_label} / {year_label})")
    def fill_payment_form(
        self,
        *,
        card_number: str,
        card_holder: str,
        month_label: str,
        year_label: str,
        cvc: str,
        amount: int = 1,
    ) -> None:
        self.amount_input.fill(str(amount))
        self.card_number_input.fill(card_number)
        self.card_holder_input.fill(card_holder)
        self.select_combobox_option(self.month_combobox, month_label)
        self.select_combobox_option(self.year_combobox, year_label)
        self.card_cvc_input.fill(cvc)

    @allure.step("Отправить форму оплаты")
    def submit_payment(self) -> None:
        self.submit_button.click()

    @allure.step("Проверить экран успешной покупки билета")
    def expect_payment_success(self) -> None:
        expect(self.success_message).to_be_visible()
        expect(self.back_home_link).to_be_visible()
