from typing import Any

import requests

from api.client import HTTPClient
from config import settings


class MoviesAPI(HTTPClient):
    def __init__(self, session: requests.Session) -> None:
        super().__init__(session=session, base_url=settings.movies_base_url)

    def get_movies(
        self,
        params: dict[str, Any] | None = None,
        expected_status: int | list[int] = 200,
    ) -> requests.Response:
        """Получение списка фильмов."""
        return self.send_request(
            method="GET",
            endpoint="/movies",
            params=params,
            expected_status=expected_status,
        )

    def get_movie(self, movie_id: int, expected_status: int | list[int] = 200) -> requests.Response:
        """Получение конкретного фильма по его ID."""
        return self.send_request(
            method="GET",
            endpoint=f"/movies/{movie_id}",
            expected_status=expected_status,
        )

    def create_movie(self, movie_data: Any, expected_status: int | list[int] = 201) -> requests.Response:
        """Создание нового фильма. Требуется токен авторизации."""
        return self.send_request(
            method="POST",
            endpoint="/movies",
            data=movie_data,
            expected_status=expected_status,
        )

    def delete_movie(self, movie_id: int, expected_status: int | list[int] = 200) -> requests.Response:
        """Удаление фильма по его ID. Требуется токен авторизации."""
        return self.send_request(
            method="DELETE",
            endpoint=f"/movies/{movie_id}",
            expected_status=expected_status,
        )

    def patch_movie(
        self,
        movie_id: int,
        movie_data: Any,
        expected_status: int | list[int] = 200,
    ) -> requests.Response:
        """Частичное обновление фильма по его ID. Требуется токен авторизации."""
        return self.send_request(
            method="PATCH",
            endpoint=f"/movies/{movie_id}",
            data=movie_data,
            expected_status=expected_status,
        )
