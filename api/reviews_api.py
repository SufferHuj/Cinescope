from typing import Any

import requests

from constants import MOVIES_API_BASE_URL
from custom_requester.custom_requester import CustomRequester


class ReviewsAPI(CustomRequester):
    """Класс для работы с API отзывов к фильмам."""

    def __init__(self, session: requests.Session) -> None:
        super().__init__(session=session, base_url=MOVIES_API_BASE_URL)

    def get_movie_reviews(self, movie_id: int, expected_status: int | list[int] = 200) -> requests.Response:
        """Получение отзывов о фильме. Доступ PUBLIC."""
        return self.send_request(
            method="GET",
            endpoint=f"/movies/{movie_id}/reviews",
            expected_status=expected_status,
        )

    def create_review(
        self,
        movie_id: int,
        review_data: dict[str, Any],
        expected_status: int | list[int] = 201,
    ) -> requests.Response:
        """Создание отзыва к фильму. Role: USER, ADMIN, SUPER_ADMIN."""
        return self.send_request(
            method="POST",
            endpoint=f"/movies/{movie_id}/reviews",
            data=review_data,
            expected_status=expected_status,
        )

    def update_review(
        self,
        movie_id: int,
        review_data: dict[str, Any],
        expected_status: int | list[int] = 200,
    ) -> requests.Response:
        """Редактирование отзыва к фильму. Role: USER, ADMIN, SUPER_ADMIN."""
        return self.send_request(
            method="PUT",
            endpoint=f"/movies/{movie_id}/reviews",
            data=review_data,
            expected_status=expected_status,
        )

    def hide_review(
        self,
        movie_id: int,
        user_id: str,
        expected_status: int | list[int] = 200,
    ) -> requests.Response:
        """Скрытие отзыва к фильму. Требуется токен авторизации."""
        return self.send_request(
            method="PATCH",
            endpoint=f"/movies/{movie_id}/reviews/hide/{user_id}",
            expected_status=expected_status,
        )

    def show_review(
        self,
        movie_id: int,
        user_id: str,
        expected_status: int | list[int] = 200,
    ) -> requests.Response:
        """Показ отзыва к фильму. Требуется токен авторизации."""
        return self.send_request(
            method="PATCH",
            endpoint=f"/movies/{movie_id}/reviews/show/{user_id}",
            expected_status=expected_status,
        )
