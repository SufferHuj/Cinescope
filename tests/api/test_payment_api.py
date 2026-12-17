import allure
import pytest

from api.api_manager import ApiManager
from api_models.auth_model import ErrorResponse
from api_models.payment_model import (
    CreatePaymentResponse,
    GetAllPaymentsResponse,
    PaymentErrorResponse,
    PaymentInfo,
)
from resources.test_card_data import PaymentCardData
from utils.data_generator import faker as global_faker


@allure.epic("Cinescope API")
@allure.feature("Payment API")
class TestPaymentAPI:
    """Класс тестов для API платежей."""

    # ПОЗИТИВНЫЕ ТЕСТЫ
    # POST /create
    @pytest.mark.smoke
    def test_create_payment_success_with_correct_data(self, common_user, payment_request_data):
        """Проверка успешного создания платежа с валидной тестовой картой."""
        response = common_user.api.payment_api.create_payment(
            payment_request_data=payment_request_data,
            expected_status=201,
        )
        payment_response = CreatePaymentResponse(**response.json())

        assert payment_response.status == "SUCCESS", "Статус платежа должен быть SUCCESS"

    # GET /user/{user_id}
    @pytest.mark.parametrize(
        "general_user,expected_code",
        [
            ("super_admin", 200),
            ("admin", 200),
        ],
        indirect=["general_user"],
        ids=["super_admin_access", "admin_access"],
    )
    def test_get_user_payments_by_id_success(self, general_user, expected_code):
        """Получение платежей пользователя по ID для ролей ADMIN и SUPER_ADMIN."""
        user_id = general_user.id or general_user.api.user_api.get_user(general_user.email).json()["id"]

        response = general_user.api.payment_api.get_user_payments_by_id(
            user_id=user_id,
            expected_status=expected_code,
        )
        payments_data = response.json()

        assert isinstance(payments_data, list), "Ответ должен содержать список платежей"
        for payment in payments_data:
            PaymentInfo(**payment)

    # GET /user
    @pytest.mark.parametrize(
        "general_user,expected_code",
        [
            ("super_admin", 200),
            pytest.param(
                "admin",
                200,
                marks=pytest.mark.xfail(
                    strict=True,
                    reason="BUG-05: GET /user платежей возвращает 403 Forbidden для роли ADMIN вместо 200 OK",
                ),
            ),
            ("common_user", 200),
        ],
        indirect=["general_user"],
        ids=["super_admin", "admin", "common_user"],
    )
    def test_get_user_payments_success(self, general_user, expected_code):
        """Проверка получения списка собственных платежей для разных ролей."""
        response = general_user.api.payment_api.get_user_payments(expected_status=expected_code)
        payments_data = response.json()

        assert isinstance(payments_data, list), "Ответ должен быть списком платежей"
        for payment in payments_data:
            PaymentInfo(**payment)

    # GET /find-all
    @pytest.mark.parametrize(
        "general_user, page, page_size, status, created_at, expected_code",
        [
            ("super_admin", 1, 10, "SUCCESS", "desc", 200),
            ("admin", 1, 10, "SUCCESS", "asc", 200),
        ],
        indirect=["general_user"],
        ids=["super_admin_access", "admin_access"],
    )
    def test_get_all_payments_success(self, general_user, page, page_size, status, created_at, expected_code):
        """Успешное получение всех платежей с пагинацией и фильтрацией."""
        response = general_user.api.payment_api.get_find_all_user_payments(
            page=page,
            page_size=page_size,
            status=status,
            created_at=created_at,
            expected_status=expected_code,
        )
        parsed = GetAllPaymentsResponse(**response.json())

        assert parsed.page == page
        assert parsed.pageSize == page_size
        assert len(parsed.payments) <= page_size

    # НЕГАТИВНЫЕ ТЕСТЫ
    # POST /create
    @pytest.mark.negative
    def test_create_payment_invalid_card(self, common_user, payment_request_data):
        """Попытка оплаты неверным номером карты (INVALID_CARD)."""
        invalid_payment_data = payment_request_data.copy()
        invalid_payment_data["card"] = invalid_payment_data["card"].copy()
        invalid_payment_data["card"]["cardNumber"] = str(global_faker.random_number(digits=16, fix_len=True))

        response = common_user.api.payment_api.create_payment(
            payment_request_data=invalid_payment_data,
            expected_status=400,
        )
        response_data = response.json()
        assert response_data.get("message"), "В ответе должно присутствовать сообщение об ошибке"

    @pytest.mark.negative
    def test_create_payment_unauthorized(self, api_manager: ApiManager, payment_request_data):
        """Проверка запрета создания платежа без авторизации."""
        api_manager.payment_api.create_payment(
            payment_request_data=payment_request_data,
            expected_status=401,
        )

    @pytest.mark.negative
    def test_create_payment_nonexistent_movie(self, common_user):
        """Проверка оплаты несуществующего фильма."""
        fake_movie_id = global_faker.random_number(digits=6, fix_len=True)
        payment_data = {
            "movieId": fake_movie_id,
            "amount": global_faker.random_int(min=100, max=10000),
            "card": PaymentCardData.VALID_CARD.copy(),
        }

        common_user.api.payment_api.create_payment(
            payment_request_data=payment_data,
            expected_status=404,
        )

    # GET /user/{user_id}
    @pytest.mark.negative
    def test_get_user_payments_by_id_forbidden_user_role(self, common_user):
        """Проверка запрета доступа для роли USER к эндпоинту /user/{user_id}."""
        common_user.api.payment_api.get_user_payments_by_id(
            user_id=common_user.id,
            expected_status=403,
        )

    @pytest.mark.negative
    def test_get_user_payments_by_id_nonexistent_user(self, super_admin):
        """Проверка ошибки при запросе платежей несуществующего пользователя."""
        fake_user_id = global_faker.uuid4()
        super_admin.api.payment_api.get_user_payments_by_id(
            user_id=fake_user_id,
            expected_status=404,
        )

    @pytest.mark.negative
    def test_get_user_payments_by_id_unauthorized(self, api_manager: ApiManager):
        """Проверка ошибки 401 при отсутствии авторизации."""
        fake_user_id = global_faker.uuid4()
        api_manager.payment_api.get_user_payments_by_id(
            user_id=fake_user_id,
            expected_status=401,
        )

    @pytest.mark.negative
    def test_get_user_payments_by_id_invalid_format(self, super_admin):
        """Проверка ошибки при невалидном формате ID пользователя."""
        invalid_user_id = global_faker.pystr(min_chars=10, max_chars=20)
        super_admin.api.payment_api.get_user_payments_by_id(
            user_id=invalid_user_id,
            expected_status=404,
        )

    # GET /user
    @pytest.mark.negative
    def test_get_user_payments_unauthorized(self, api_manager: ApiManager):
        """Проверка получения списка платежей без авторизации."""
        api_manager.payment_api.get_user_payments(expected_status=401)

    # GET /find-all
    @pytest.mark.negative
    @pytest.mark.parametrize(
        "page, page_size, status, created_at, expected_code",
        [
            (0, 10, "SUCCESS", "asc", 400),
            (1, 0, "SUCCESS", "asc", 400),
            (1, 10, "INVALID", "asc", 400),
            (1, 10, "SUCCESS", "inv", 400),
        ],
        ids=["invalid_page", "invalid_page_size", "invalid_status", "invalid_sort"],
    )
    def test_get_find_all_user_payments_invalid_params(
        self,
        super_admin,
        page,
        page_size,
        status,
        created_at,
        expected_code,
    ):
        """Проверка валидации невалидных query-параметров в GET /find-all."""
        response = super_admin.api.payment_api.get_find_all_user_payments(
            page=page,
            page_size=page_size,
            status=status,
            created_at=created_at,
            expected_status=expected_code,
        )
        error_data = ErrorResponse(**response.json())
        assert error_data.statusCode == 400
        assert error_data.error == "Bad Request"

    @pytest.mark.negative
    def test_get_find_all_user_payments_negative(self, common_user):
        """Проверка ограничения доступа к /find-all для роли USER."""
        response = common_user.api.payment_api.get_find_all_user_payments(
            page=1,
            page_size=10,
            status="SUCCESS",
            created_at="asc",
            expected_status=403,
        )
        error_data = PaymentErrorResponse(**response.json())

        assert error_data.error == "Forbidden"
        assert error_data.message == "Forbidden resource"

    @pytest.mark.negative
    def test_get_find_all_user_payments_unauthorized(self, api_manager: ApiManager):
        """Проверка получения всех платежей без авторизации."""
        api_manager.payment_api.get_find_all_user_payments(
            page=1,
            page_size=10,
            status="SUCCESS",
            created_at="asc",
            expected_status=401,
        )
