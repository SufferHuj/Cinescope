from typing import Any

import requests

from api.client import HTTPClient
from config import settings


class PaymentAPI(HTTPClient):
    def __init__(self, session: requests.Session) -> None:
        super().__init__(session=session, base_url=settings.payment_base_url)

    def create_payment(
        self,
        payment_request_data: dict[str, Any],
        expected_status: int | list[int] = 201,
    ) -> requests.Response:
        """Создание платежа."""
        return self.send_request(
            method="POST",
            endpoint="/create",
            data=payment_request_data,
            expected_status=expected_status,
        )

    def get_user_payments(self, expected_status: int | list[int] = 200) -> requests.Response:
        """Получение платежей текущего пользователя."""
        return self.send_request(
            method="GET",
            endpoint="/user",
            expected_status=expected_status,
        )

    def get_user_payments_by_id(
        self,
        user_id: str,
        expected_status: int | list[int] = 200,
    ) -> requests.Response:
        """Получение платежей пользователя по ID."""
        return self.send_request(
            method="GET",
            endpoint=f"/user/{user_id}",
            expected_status=expected_status,
        )

    def get_find_all_user_payments(
        self,
        page: int | None = None,
        page_size: int | None = None,
        status: str | None = None,
        created_at: str | None = None,
        expected_status: int | list[int] = 200,
    ) -> requests.Response:
        """Получение всех платежей пользователей с пагинацией и фильтрацией."""
        params: dict[str, Any] = {}
        if page is not None:
            params["page"] = page
        if page_size is not None:
            params["pageSize"] = page_size
        if status is not None:
            params["status"] = status
        if created_at is not None:
            params["createdAt"] = created_at

        return self.send_request(
            method="GET",
            endpoint="/find-all",
            params=params,
            expected_status=expected_status,
        )
