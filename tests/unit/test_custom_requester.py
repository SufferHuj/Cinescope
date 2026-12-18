"""Unit-тесты HTTP-клиента CustomRequester, AuthAPI и маскировки секретов (без сети)."""

import allure
import pytest
import requests
from pydantic import BaseModel

from api.auth_api import AuthAPI
from custom_requester.custom_requester import (
    CustomRequester,
    UnexpectedStatusCodeError,
    _mask_headers,
    _mask_sensitive_data,
)

pytestmark = pytest.mark.unit


class _DummyPayload(BaseModel):
    name: str
    optional_field: str | None = None


@allure.epic("Framework Unit Tests")
@allure.feature("CustomRequester & Secret Masking")
class TestCustomRequesterUnit:
    """Модульные проверки логики CustomRequester и AuthAPI с моками HTTP-сессии."""

    def test_mask_sensitive_data_nested(self):
        """Рекурсивная маскировка паролей, токенов и данных карт во вложенных структурах."""
        raw = {
            "email": "user@example.com",
            "password": "SecretPassword1",
            "passwordRepeat": "SecretPassword1",
            "tokens": [
                {"accessToken": "eyJhbGci...", "refreshToken": "eyJ0eXAi...", "role": "USER"},
            ],
            "card": {
                "cardNumber": "4242424242424242",
                "securityCode": 123,
                "cardHolder": "Test User",
            },
        }

        masked = _mask_sensitive_data(raw)

        assert masked["email"] == "user@example.com"
        assert masked["password"] == "***"
        assert masked["passwordRepeat"] == "***"
        assert masked["tokens"][0]["accessToken"] == "***"
        assert masked["tokens"][0]["refreshToken"] == "***"
        assert masked["tokens"][0]["role"] == "USER"
        assert masked["card"]["cardNumber"] == "***"
        assert masked["card"]["securityCode"] == "***"
        assert masked["card"]["cardHolder"] == "Test User"

    def test_mask_headers_hides_authorization_and_cookies(self):
        """Заголовки Authorization, Cookie и X-API-Key маскируются в curl-логе."""
        headers = {
            "Authorization": "Bearer super_secret_jwt_token",
            "Cookie": "session_id=abc123",
            "X-API-Key": "raw_key",
            "Content-Type": "application/json",
        }

        formatted = _mask_headers(headers)

        assert "super_secret_jwt_token" not in formatted
        assert "abc123" not in formatted
        assert "raw_key" not in formatted
        assert "-H 'Authorization: Bearer ***'" in formatted
        assert "-H 'Cookie: ***'" in formatted
        assert "-H 'Content-Type: application/json'" in formatted

    def test_requester_preserves_existing_session_auth_header(self):
        """Инициализация нового клиента на общей сессии не затирает существующий Authorization."""
        http_session = requests.Session()
        http_session.headers["Authorization"] = "Bearer existing_token"

        requester = CustomRequester(session=http_session, base_url="https://example.test/")

        assert requester.session.headers["Authorization"] == "Bearer existing_token"
        assert requester.base_url == "https://example.test"
        http_session.close()

    def test_send_request_serializes_pydantic_and_passes_timeout(self, mocker):
        """Pydantic-модель сериализуется с exclude_unset=True, а timeout передаётся в session.request."""
        http_session = requests.Session()
        requester = CustomRequester(session=http_session, base_url="https://example.test", timeout=12)

        fake_response = requests.Response()
        fake_response.status_code = 201
        fake_response._content = b'{"ok": true}'
        mocked_request = mocker.patch.object(http_session, "request", return_value=fake_response)

        payload = _DummyPayload(name="Inception")
        response = requester.send_request(
            method="POST",
            endpoint="/movies",
            data=payload,
            expected_status=201,
            need_logging=False,
        )

        assert response.status_code == 201
        mocked_request.assert_called_once()
        call_kwargs = mocked_request.call_args.kwargs
        assert call_kwargs["method"] == "POST"
        assert call_kwargs["url"] == "https://example.test/movies"
        assert call_kwargs["json"] == {"name": "Inception"}
        assert call_kwargs["timeout"] == 12
        http_session.close()

    def test_send_request_raises_informative_error_on_unexpected_status(self, mocker):
        """При неожиданном HTTP-статусе выбрасывается UnexpectedStatusCodeError с замаскированными секретами."""
        http_session = requests.Session()
        requester = CustomRequester(session=http_session, base_url="https://example.test")

        fake_response = requests.Response()
        fake_response.status_code = 403
        fake_response._content = b'{"error": "Forbidden", "message": "Access denied", "accessToken": "leaked_jwt"}'
        mocker.patch.object(http_session, "request", return_value=fake_response)

        with pytest.raises(UnexpectedStatusCodeError) as exc_info:
            requester.send_request("DELETE", "/movies/42", expected_status=200, need_logging=False)

        msg = str(exc_info.value)
        assert "DELETE https://example.test/movies/42" in msg
        assert "got 403, expected 200" in msg
        assert "Access denied" in msg
        assert "leaked_jwt" not in msg
        assert '"accessToken": "***"' in msg
        http_session.close()

    def test_send_request_supports_list_and_none_expected_status(self, mocker):
        """expected_status поддерживает список кодов и None (отключение проверки)."""
        http_session = requests.Session()
        requester = CustomRequester(session=http_session, base_url="https://example.test")

        fake_response = requests.Response()
        fake_response.status_code = 409
        fake_response._content = b"{}"
        mocker.patch.object(http_session, "request", return_value=fake_response)

        resp_list = requester.send_request("POST", "/genres", expected_status=[201, 409], need_logging=False)
        resp_none = requester.send_request("POST", "/genres", expected_status=None, need_logging=False)

        assert resp_list.status_code == 409
        assert resp_none.status_code == 409
        http_session.close()

    def test_auth_api_authenticate_does_not_repeat_request_on_401(self, mocker):
        """При 401 AuthAPI.authenticate завершает попытку сразу без лишних повторных HTTP-вызовов."""
        http_session = requests.Session()
        auth_api = AuthAPI(session=http_session)

        fake_response = requests.Response()
        fake_response.status_code = 401
        fake_response._content = b'{"error": "Unauthorized"}'
        mocked_request = mocker.patch.object(http_session, "request", return_value=fake_response)

        with pytest.raises(UnexpectedStatusCodeError):
            auth_api.authenticate(("user@example.com", "wrong_pass"))

        assert mocked_request.call_count == 1
        http_session.close()
