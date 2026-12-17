from typing import Any

import requests

from constants import BASE_URL, LOGIN_ENDPOINT, REGISTER_ENDPOINT
from custom_requester.custom_requester import CustomRequester


class AuthAPI(CustomRequester):
    """Класс для работы с API аутентификации."""

    def __init__(self, session: requests.Session) -> None:
        super().__init__(session=session, base_url=BASE_URL)

    def register_user(self, user_data: Any, expected_status: int | list[int] = 201) -> requests.Response:
        """Регистрация нового пользователя."""
        return self.send_request(
            method="POST",
            endpoint=REGISTER_ENDPOINT,
            data=user_data,
            expected_status=expected_status,
        )

    def login_user(self, login_data: dict[str, Any], expected_status: int | list[int] = 201) -> requests.Response:
        """Авторизация пользователя."""
        return self.send_request(
            method="POST",
            endpoint=LOGIN_ENDPOINT,
            data=login_data,
            expected_status=expected_status,
        )

    def authenticate(self, user_creds: tuple[str, str]) -> str:
        """Аутентификация пользователя и установка Bearer-токена в заголовки сессии."""
        login_data = {
            "email": user_creds[0],
            "password": user_creds[1],
        }

        response = self.login_user(login_data, expected_status=[200, 201]).json()
        if "accessToken" not in response:
            raise KeyError("accessToken is missing in login response")

        token: str = response["accessToken"]
        self._update_session_headers(Authorization=f"Bearer {token}")
        return token
