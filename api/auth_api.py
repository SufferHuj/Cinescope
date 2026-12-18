import random
import time
from typing import Any

import requests

from constants import BASE_URL, LOGIN_ENDPOINT, REGISTER_ENDPOINT
from custom_requester.custom_requester import (
    CustomRequester,
    UnexpectedStatusCodeError,
    format_masked_response_preview,
)


class AuthAPI(CustomRequester):
    """Класс для работы с API аутентификации."""

    def __init__(self, session: requests.Session) -> None:
        super().__init__(session=session, base_url=BASE_URL)
        self.login_payload: dict[str, Any] | None = None

    def register_user(self, user_data: Any, expected_status: int | list[int] = 201) -> requests.Response:
        """Регистрация нового пользователя."""
        return self.send_request(
            method="POST",
            endpoint=REGISTER_ENDPOINT,
            data=user_data,
            expected_status=expected_status,
        )

    def login_user(
        self, login_data: dict[str, Any], expected_status: int | list[int] | None = 201
    ) -> requests.Response:
        """Авторизация пользователя."""
        return self.send_request(
            method="POST",
            endpoint=LOGIN_ENDPOINT,
            data=login_data,
            expected_status=expected_status,
        )

    def authenticate(self, user_creds: tuple[str, str], max_attempts: int = 3) -> str:
        """Аутентификация пользователя и установка Bearer-токена в заголовки сессии.

        Включает retry с небольшим jitter на случай конкурентного логина одной учётной
        записи из нескольких воркеров pytest-xdist (гонка записи refresh-токена на бэкенде).
        """
        login_data = {
            "email": user_creds[0],
            "password": user_creds[1],
        }

        last_response: requests.Response | None = None
        for attempt in range(1, max_attempts + 1):
            last_response = self.login_user(login_data, expected_status=None)
            if last_response.status_code in (200, 201):
                break
            if last_response.status_code >= 500 and attempt < max_attempts:
                time.sleep(0.25 * attempt + random.uniform(0.05, 0.25))
                continue
            break

        if last_response is None or last_response.status_code not in (200, 201):
            status = last_response.status_code if last_response is not None else "no_response"
            preview = format_masked_response_preview(last_response) if last_response is not None else ""
            raise UnexpectedStatusCodeError(
                f"Unexpected status code for POST {self.base_url}{LOGIN_ENDPOINT}: "
                f"got {status}, expected [200, 201]. Response body: {preview}"
            )

        response = last_response.json()
        if "accessToken" not in response:
            raise KeyError("accessToken is missing in login response")

        token: str = response["accessToken"]
        self.login_payload = response
        self._update_session_headers(Authorization=f"Bearer {token}")
        return token
