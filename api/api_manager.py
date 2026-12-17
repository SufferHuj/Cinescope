import requests

from api.auth_api import AuthAPI
from api.genres_api import GenresAPI
from api.movies_api import MoviesAPI
from api.payment_api import PaymentAPI
from api.reviews_api import ReviewsAPI
from api.user_api import UserAPI


class ApiManager:
    """Фасад для управления API-клиентами с единой HTTP-сессией."""

    def __init__(self, session: requests.Session) -> None:
        self.session = session
        self.auth_api = AuthAPI(session)
        self.user_api = UserAPI(session)
        self.movies_api = MoviesAPI(session)
        self.genres_api = GenresAPI(session)
        self.reviews_api = ReviewsAPI(session)
        self.payment_api = PaymentAPI(session)

    def close_session(self) -> None:
        """Закрывает HTTP-сессию для освобождения ресурсов."""
        self.session.close()

    def __enter__(self) -> "ApiManager":
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        self.close_session()
