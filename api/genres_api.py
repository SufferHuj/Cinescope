from typing import Any

import requests

from constants import MOVIES_API_BASE_URL
from custom_requester.custom_requester import CustomRequester


class GenresAPI(CustomRequester):
    """Класс для работы с API жанров фильмов."""

    def __init__(self, session: requests.Session) -> None:
        super().__init__(session=session, base_url=MOVIES_API_BASE_URL)

    def get_genres(self, expected_status: int | list[int] = 200) -> requests.Response:
        """Получение списка жанров фильмов."""
        return self.send_request(
            method="GET",
            endpoint="/genres",
            expected_status=expected_status,
        )

    def get_genre_by_id(self, genre_id: int, expected_status: int | list[int] = 200) -> requests.Response:
        """Получение жанра по ID."""
        return self.send_request(
            method="GET",
            endpoint=f"/genres/{genre_id}",
            expected_status=expected_status,
        )

    def create_genre(self, genre_data: dict[str, Any], expected_status: int | list[int] = 201) -> requests.Response:
        """Создание нового жанра. Требуется токен авторизации с ролью SUPER_ADMIN."""
        return self.send_request(
            method="POST",
            endpoint="/genres",
            data=genre_data,
            expected_status=expected_status,
        )

    def delete_genre_by_id(self, genre_id: int, expected_status: int | list[int] = 200) -> requests.Response:
        """Удаление жанра по ID. Требуется токен авторизации с ролью SUPER_ADMIN."""
        return self.send_request(
            method="DELETE",
            endpoint=f"/genres/{genre_id}",
            expected_status=expected_status,
        )
