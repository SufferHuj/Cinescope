from collections.abc import Callable, Generator

import pytest
import requests

from api.api_manager import ApiManager
from constants import BASE_URL
from custom_requester.custom_requester import CustomRequester


@pytest.fixture(scope="session")
def requester() -> Generator[CustomRequester, None, None]:
    """Фикстура для создания базового экземпляра CustomRequester."""
    http_session = requests.Session()
    yield CustomRequester(session=http_session, base_url=BASE_URL)
    http_session.close()


@pytest.fixture(scope="session")
def session() -> Generator[requests.Session, None, None]:
    """Фикстура для создания неавторизованной HTTP-сессии."""
    http_session = requests.Session()
    yield http_session
    http_session.close()


@pytest.fixture(scope="session")
def api_manager(session: requests.Session) -> ApiManager:
    """Неавторизованный ApiManager. Не должен мутироваться токенами авторизации."""
    return ApiManager(session)


@pytest.fixture(scope="function")
def user_session() -> Generator[Callable[[], ApiManager], None, None]:
    """Фабрика изолированных HTTP-сессий для пользователей в рамках теста."""
    user_pool: list[ApiManager] = []

    def _create_user_session() -> ApiManager:
        http_session = requests.Session()
        manager = ApiManager(http_session)
        user_pool.append(manager)
        return manager

    yield _create_user_session

    for manager in user_pool:
        manager.close_session()
