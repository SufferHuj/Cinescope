"""UI-тесты перехвата сети и инъекции сбоев (Playwright `page.route`) для Cinescope."""

import json
import re
from typing import Any

import allure
import pytest
from playwright.sync_api import Page, Route, expect

from config import settings
from resources.test_card_data import PaymentCardData
from ui_models import MoviesPage, PaymentPage, ProfilePage

pytestmark = pytest.mark.ui


def fulfill_cors_json(route: Route, *, status: int, body: Any) -> None:
    """Отдаёт JSON-мок с корректными CORS-заголовками для кросс-доменных микросервисов Cinescope."""
    ui_origin = settings.ui_base_url.rstrip("/")
    cors_headers = {
        "Access-Control-Allow-Origin": ui_origin,
        "Access-Control-Allow-Credentials": "true",
        "Access-Control-Allow-Methods": "GET, POST, PUT, PATCH, DELETE, OPTIONS",
        "Access-Control-Allow-Headers": "Content-Type, Authorization",
    }
    if route.request.method == "OPTIONS":
        route.fulfill(status=204, headers=cors_headers)
        return
    route.fulfill(
        status=status,
        content_type="application/json",
        headers=cors_headers,
        body=json.dumps(body),
    )


@allure.epic("Cinescope UI")
@allure.feature("Network Interception & Fault Injection (page.route)")
class TestNetworkMockingUI:
    """Проверки устойчивости UI к сбоям микросервисов и рендеринга граничных состояний без записи в БД."""

    @allure.story("Отказоустойчивость формы оплаты при сбое платёжного шлюза (HTTP 500)")
    @pytest.mark.negative
    def test_ui_payment_500_fault_injection_shows_service_unavailable_toast(
        self,
        authenticated_page: Page,
        create_movie: int,
    ):
        """При ответе 500 от Payment API фронтенд показывает уведомление 'Сервис временно недоступен'."""
        authenticated_page.route(
            re.compile(r"^https?://payment\.[^/]+/create(\?.*)?$"),
            lambda route: fulfill_cors_json(
                route,
                status=500,
                body={"statusCode": 500, "message": "Internal payment gateway failure"},
            ),
        )

        payment_page = PaymentPage(authenticated_page)
        payment_page.open_payment(create_movie)

        card = PaymentCardData.VALID_CARD
        payment_page.amount_input.fill("1")
        payment_page.card_number_input.fill(str(card["cardNumber"]))
        payment_page.card_holder_input.fill(str(card["cardHolder"]))
        payment_page.select_combobox_option(payment_page.month_combobox, "Декабрь")

        payment_page.year_combobox.click()
        first_year = authenticated_page.get_by_role("option").first
        expect(first_year).to_be_visible()
        first_year.click()

        payment_page.card_cvc_input.fill(str(card["securityCode"]))
        payment_page.submit_payment()

        expect(authenticated_page.get_by_text("Сервис временно недоступен")).to_be_visible()
        expect(payment_page.success_message).to_be_hidden()

    @allure.story("Рендеринг таблицы платежей в профиле на замоканных данных Payment API")
    def test_ui_profile_renders_mocked_payments_history_via_route_interception(
        self,
        authenticated_page: Page,
    ):
        """Профиль корректно отрисовывает строки с разными статусами ('SUCCESS' и 'INVALID_CARD') из мок-ответа."""
        mocked_payments = [
            {
                "id": 901001,
                "userId": "00000000-0000-0000-0000-000000000001",
                "movieId": 77701,
                "amount": 3,
                "total": 1050,
                "status": "SUCCESS",
                "createdAt": "2026-12-18T08:00:00.000Z",
            },
            {
                "id": 901002,
                "userId": "00000000-0000-0000-0000-000000000001",
                "movieId": 77702,
                "amount": 1,
                "total": 350,
                "status": "INVALID_CARD",
                "createdAt": "2026-12-18T09:15:00.000Z",
            },
        ]
        authenticated_page.route(
            re.compile(r"^https?://payment\.[^/]+/user(\?.*)?$"),
            lambda route: fulfill_cors_json(route, status=200, body=mocked_payments),
        )

        profile_page = ProfilePage(authenticated_page)
        profile_page.open_profile()

        profile_page.expect_payment_row(movie_id=77701, amount=3, status="SUCCESS")
        profile_page.expect_payment_row(movie_id=77702, amount=1, status="INVALID_CARD")
        expect(profile_page.empty_payments_text).to_be_hidden()

    @allure.story("Подмена списка жанров в фильтре каталога через мок Genres API")
    def test_ui_catalog_renders_custom_mocked_genre_from_genres_api(self, page: Page):
        """Каталог подгружает замоканный жанр в Radix Select и корректно подставляет его ID в URL."""
        mocked_genres = [
            {"id": 1, "name": "Драма"},
            {"id": 999, "name": "Киберпанк-нуар"},
        ]
        page.route(
            re.compile(r"^https?://api\.[^/]+/genres(\?.*)?$"),
            lambda route: fulfill_cors_json(route, status=200, body=mocked_genres),
        )

        movies_page = MoviesPage(page)
        movies_page.open_catalog()
        movies_page.filter_by_genre("Киберпанк-нуар")
        movies_page.expect_url_query_param("genreId", "999")
