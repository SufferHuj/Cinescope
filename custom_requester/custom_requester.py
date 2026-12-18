import json
import logging
import os
from typing import Any

import allure
import requests
from pydantic import BaseModel

from config import settings
from constants import BASE_URL, GREEN, HEADERS, PURPLE, RED, RESET

SENSITIVE_HEADERS = frozenset({"authorization", "cookie", "set-cookie", "x-api-key"})
SENSITIVE_BODY_KEYS = frozenset(
    {
        "password",
        "passwordRepeat",
        "accessToken",
        "refreshToken",
        "token",
        "securityCode",
        "cardNumber",
    }
)


class UnexpectedStatusCodeError(AssertionError):
    """Исключение при несовпадении фактического и ожидаемого HTTP-статуса."""


def _mask_sensitive_data(data: Any) -> Any:
    """Рекурсивно маскирует чувствительные поля в JSON-структурах перед логированием."""
    if isinstance(data, dict):
        return {
            key: "***" if key in SENSITIVE_BODY_KEYS else _mask_sensitive_data(value) for key, value in data.items()
        }
    if isinstance(data, list):
        return [_mask_sensitive_data(item) for item in data]
    return data


def _mask_headers(headers: Any) -> str:
    """Форматирует заголовки для curl-лога с маскировкой токенов и cookie."""
    masked = []
    for header, value in headers.items():
        if header.lower() in SENSITIVE_HEADERS:
            safe_value = "Bearer ***" if str(value).lower().startswith("bearer ") else "***"
        else:
            safe_value = value
        masked.append(f"-H '{header}: {safe_value}'")
    return " \\ ".join(masked)


def format_masked_response_preview(response: requests.Response, limit: int = 500) -> str:
    """Возвращает безопасное (с замаскированными секретами) превью тела ответа для логов и исключений."""
    try:
        if response.content:
            masked_json = _mask_sensitive_data(response.json())
            text = json.dumps(masked_json, ensure_ascii=False)
        else:
            text = response.text
    except (ValueError, json.JSONDecodeError):
        text = response.text
    return text[:limit]


class CustomRequester:
    """Базовый HTTP-клиент с логированием запросов/ответов и проверкой статус-кодов."""

    def __init__(
        self,
        session: requests.Session,
        base_url: str = BASE_URL,
        default_headers: dict[str, str] | None = None,
        timeout: int = settings.api_timeout,
    ) -> None:
        self.session = session
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.base_headers = HEADERS.copy()
        if default_headers:
            self.base_headers.update(default_headers)

        # Добавляем базовые заголовки, не перезатирая уже установленные (например, Authorization)
        for key, value in self.base_headers.items():
            self.session.headers.setdefault(key, value)

        self.logger = logging.getLogger(self.__class__.__name__)
        self.logger.setLevel(logging.INFO)

    def send_request(
        self,
        method: str,
        endpoint: str,
        data: Any = None,
        params: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
        expected_status: int | list[int] | tuple[int, ...] | None = 200,
        need_logging: bool = True,
        timeout: int | None = None,
    ) -> requests.Response:
        """Универсальный метод для отправки HTTP-запросов."""
        url = f"{self.base_url}{endpoint}"

        request_headers = dict(self.session.headers)
        if headers:
            request_headers.update(headers)

        if isinstance(data, BaseModel):
            data = data.model_dump(exclude_unset=True)

        with allure.step(f"HTTP {method} {url}"):
            response = self.session.request(
                method=method,
                url=url,
                json=data,
                params=params,
                headers=request_headers,
                timeout=timeout or self.timeout,
            )

            if need_logging:
                self.log_request_and_response(response)

        if expected_status is not None:
            expected_codes = (
                tuple(expected_status) if isinstance(expected_status, (list, tuple)) else (expected_status,)
            )
            if response.status_code not in expected_codes:
                response_preview = format_masked_response_preview(response)
                raise UnexpectedStatusCodeError(
                    f"Unexpected status code for {method} {url}: "
                    f"got {response.status_code}, expected {expected_status}. "
                    f"Response body: {response_preview}"
                )

        return response

    def _update_session_headers(self, **kwargs: str) -> None:
        """Обновление заголовков HTTP-сессии."""
        self.session.headers.update(kwargs)

    def log_request_and_response(self, response: requests.Response) -> None:
        """Логирование HTTP-запросов и ответов с маскировкой чувствительных данных."""
        try:
            request = response.request
            headers = _mask_headers(request.headers)

            test_info = os.environ.get("PYTEST_CURRENT_TEST", "").replace(" (call)", "")
            full_test_name = f"pytest {test_info}"
            test_color = RED if response.status_code >= 400 else GREEN

            body = ""
            if request.body is not None:
                if isinstance(request.body, bytes):
                    body_text = request.body.decode("utf-8", errors="replace")
                elif isinstance(request.body, str):
                    body_text = request.body
                else:
                    body_text = str(request.body)

                try:
                    body_json = _mask_sensitive_data(json.loads(body_text))
                    body_text = json.dumps(body_json, ensure_ascii=False)
                except (ValueError, json.JSONDecodeError):
                    pass

                body = f"-d '{body_text}' \n" if body_text != "{}" else ""

            self.logger.info(f"\n{'=' * 35} {PURPLE}REQUEST{RESET} {'=' * 35}")
            self.logger.info(
                f"{test_color}{full_test_name}{RESET}\n"
                f"curl -X {PURPLE}{request.method} {request.url}{RESET} \\\n"
                f"{headers} \\\n"
                f"{body}"
            )

            try:
                if response.content:
                    response_json = _mask_sensitive_data(response.json())
                    response_data = json.dumps(response_json, indent=4, ensure_ascii=False)
                else:
                    response_data = response.text
            except (ValueError, json.JSONDecodeError):
                response_data = response.text

            self.logger.info(f"\n{'=' * 34} {PURPLE}RESPONSE{RESET} {'=' * 35}")
            status_color = GREEN if response.ok else RED
            data_color = "" if response.ok else RED
            self.logger.info(
                f"\tSTATUS_CODE: {status_color}{response.status_code}{RESET}\nDATA: {data_color}{response_data}{RESET}"
            )
            allure.attach(
                f"curl -X {request.method} {request.url} \\\n{headers} \\\n{body}\n\n"
                f"STATUS: {response.status_code}\n{response_data}",
                name=f"{request.method} {request.url} -> {response.status_code}",
                attachment_type=allure.attachment_type.TEXT,
            )
        except Exception as exc:
            self.logger.warning(f"Logging went wrong: {type(exc).__name__} - {exc}")
