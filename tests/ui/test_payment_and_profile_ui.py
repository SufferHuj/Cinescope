"""UI и UI↔API E2E-тесты покупки билетов (/payment) и личного кабинета (/profile)."""

import allure
import pytest
from playwright.sync_api import Page, expect

from entities.user import User
from resources.test_card_data import PaymentCardData
from ui_models import MovieDetailsPage, PaymentPage, ProfilePage

pytestmark = pytest.mark.ui


@allure.epic("Cinescope UI")
@allure.feature("Ticket Purchase & User Profile")
class TestPaymentAndProfileUI:
    """Сценарии личного кабинета и сквозной покупки билета с проверкой в Payment API и профиле."""

    @allure.story("Отображение данных пользователя и пустой истории покупок в профиле")
    def test_ui_profile_renders_authenticated_user_info_and_empty_payments(
        self,
        authenticated_page: Page,
        common_user: User,
    ):
        """Новый авторизованный пользователь видит свои учётные данные и сообщение об отсутствии билетов."""
        login_payload = common_user.api.auth_api.login_payload
        assert login_payload is not None
        user_info = login_payload["user"]

        profile_page = ProfilePage(authenticated_page)
        profile_page.open_profile()
        profile_page.expect_user_info(
            user_id=user_info["id"],
            full_name=user_info["fullName"],
            email=user_info["email"],
            role="USER",
        )
        profile_page.expect_no_payments()

    @allure.story("Сквозная покупка билета на UI с верификацией в Payment API и таблице профиля")
    @pytest.mark.smoke
    @pytest.mark.e2e
    def test_ui_buy_ticket_e2e_persists_payment_in_api_and_profile(
        self,
        authenticated_page: Page,
        common_user: User,
        create_movie: int,
    ):
        """Покупка билета со страницы фильма проводит реальный платёж (201 SUCCESS) и отображает его в профиле.

        Примечание: учебный mock-шлюз оплаты принимает только тестовую карту со сроком '12/25',
        а UI строит список лет от текущего года в браузере. Установка виртуальных часов страницы
        на 2025 год позволяет выбрать '2025' в Radix Select и выполнить реальную E2E-транзакцию.
        """
        authenticated_page.clock.set_fixed_time("2025-06-15T12:00:00Z")

        details_page = MovieDetailsPage(authenticated_page)
        payment_page = PaymentPage(authenticated_page)
        profile_page = ProfilePage(authenticated_page)

        # 1. Переход со страницы фильма на /payment?movieId=<id>
        details_page.open_movie(create_movie)
        details_page.expect_authenticated()
        details_page.click_buy_ticket()
        payment_page.expect_on_payment_page(create_movie)

        # 2. Заполнение реквизитов тестовой карты и оплата 2 билетов
        card = PaymentCardData.VALID_CARD
        payment_page.fill_payment_form(
            card_number=str(card["cardNumber"]),
            card_holder=str(card["cardHolder"]),
            month_label="Декабрь",
            year_label="2025",
            cvc=str(card["securityCode"]),
            amount=2,
        )
        payment_page.submit_payment()
        payment_page.expect_payment_success()

        # 3. Верификация созданного платежа в микросервисе Payment API
        payments = common_user.api.payment_api.get_user_payments(expected_status=200).json()
        matching = [p for p in payments if p["movieId"] == create_movie]
        assert len(matching) == 1
        assert matching[0]["amount"] == 2
        assert matching[0]["status"] == "SUCCESS"

        # 4. Верификация отображения купленного билета в разделе 'Платежи' личного кабинета (/profile)
        profile_page.open_profile()
        profile_page.expect_payment_row(movie_id=create_movie, amount=2, status="SUCCESS")

    @allure.story("Дефект смены календарного года в форме оплаты (2026+ против захардкоженного 12/25)")
    @pytest.mark.negative
    @pytest.mark.xfail(
        strict=True,
        reason=(
            "BUG-07: В 2026+ году выпадающий список 'Год' на UI предлагает только 2026..2035, "
            "но mock-сервис оплаты отклоняет тестовую карту с любым годом кроме захардкоженного '12/25'"
        ),
    )
    def test_ui_buy_ticket_with_current_calendar_year_dropdown(
        self,
        authenticated_page: Page,
        create_movie: int,
    ):
        """Оплата тестовой картой с первым доступным в текущем году значением выпадающего списка 'Год'."""
        payment_page = PaymentPage(authenticated_page)
        payment_page.open_payment(create_movie)

        card = PaymentCardData.VALID_CARD
        payment_page.amount_input.fill("1")
        payment_page.card_number_input.fill(str(card["cardNumber"]))
        payment_page.card_holder_input.fill(str(card["cardHolder"]))
        payment_page.select_combobox_option(payment_page.month_combobox, "Декабрь")

        # Выбираем первый доступный год в реальном UI без подмены системных часов
        payment_page.year_combobox.click()
        first_year_option = authenticated_page.get_by_role("option").first
        expect(first_year_option).to_be_visible()
        first_year_option.click()

        payment_page.card_cvc_input.fill(str(card["securityCode"]))
        payment_page.submit_payment()
        expect(payment_page.success_message).to_be_visible(timeout=4_000)
