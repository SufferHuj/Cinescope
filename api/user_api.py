from typing import Any

import requests

from constants import BASE_URL
from custom_requester.custom_requester import CustomRequester


class UserAPI(CustomRequester):
    """Класс для работы с API пользователей."""

    def __init__(self, session: requests.Session) -> None:
        super().__init__(session=session, base_url=BASE_URL)

    def get_user(self, user_locator: str, expected_status: int | list[int] = 200) -> requests.Response:
        """Получение информации о пользователе по ID или email."""
        return self.send_request(
            method="GET",
            endpoint=f"/user/{user_locator}",
            expected_status=expected_status,
        )

    def get_users(
        self,
        page_size: int | None = None,
        page: int | None = None,
        roles: list[str] | None = None,
        created_at: str | None = None,
        expected_status: int | list[int] = 200,
    ) -> requests.Response:
        """Получение списка пользователей с фильтрацией и пагинацией."""
        params: dict[str, Any] = {}
        if page_size is not None:
            params["pageSize"] = page_size
        if page is not None:
            params["page"] = page
        if roles is not None:
            params["roles"] = roles
        if created_at is not None:
            params["createdAt"] = created_at

        return self.send_request(
            method="GET",
            endpoint="/user",
            params=params,
            expected_status=expected_status,
        )

    def create_user(self, user_data: Any, expected_status: int | list[int] = 201) -> requests.Response:
        """Создание пользователя."""
        return self.send_request(
            method="POST",
            endpoint="/user",
            data=user_data,
            expected_status=expected_status,
        )

    def patch_user(
        self,
        user_id: str,
        user_data: dict[str, Any],
        expected_status: int | list[int] = 200,
    ) -> requests.Response:
        """Обновление данных пользователя."""
        return self.send_request(
            method="PATCH",
            endpoint=f"/user/{user_id}",
            data=user_data,
            expected_status=expected_status,
        )

    def delete_user(self, user_id: str, expected_status: int | list[int] = 200) -> requests.Response:
        """Удаление пользователя."""
        original_cookies = self.session.cookies.copy()
        self.session.cookies.clear()
        try:
            return self.send_request(
                method="DELETE",
                endpoint=f"/user/{user_id}",
                expected_status=expected_status,
            )
        finally:
            self.session.cookies.update(original_cookies)

    def clean_up_user(self, user_id: str) -> None:
        """Безопасное удаление пользователя в teardown (игнорирует 404)."""
        response = self.delete_user(user_id=user_id, expected_status=[200, 404])
        if response.status_code == 404:
            self.logger.info(f"User {user_id} already deleted before cleanup; skipping.")
