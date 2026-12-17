import socket
from collections.abc import Callable, Generator
from functools import lru_cache

import pytest
import requests

from api.api_manager import ApiManager
from config import settings
from constants import BASE_URL
from custom_requester.custom_requester import CustomRequester


@lru_cache(maxsize=1)
def _probe_stage_http() -> tuple[bool, str]:
    """Однократная проверка сетевой доступности HTTP стенда Cinescope за сессию (с 1 повтором от флаков сети)."""
    url = f"{settings.movies_base_url.rstrip('/')}/genres"
    last_error = ""
    for _ in range(2):
        try:
            resp = requests.get(url, timeout=10)
            if resp.status_code < 500:
                return True, ""
            last_error = f"HTTP {resp.status_code} от {url}"
        except requests.RequestException as exc:
            last_error = f"{type(exc).__name__}: {exc}"
    return False, last_error


@lru_cache(maxsize=1)
def _probe_stage_db() -> tuple[bool, str]:
    """Однократная проверка TCP-доступности Stage PostgreSQL за сессию (с 1 повтором)."""
    host = settings.active_db_host
    port = settings.active_db_port
    if not host:
        return False, "DB_MOVIES_HOST не задан"
    last_error = ""
    for _ in range(2):
        try:
            with socket.create_connection((host, port), timeout=10):
                return True, ""
        except OSError as exc:
            last_error = f"{type(exc).__name__} ({host}:{port}): {exc}"
    return False, last_error


@pytest.fixture(autouse=True)
def ensure_stage_available(request: pytest.FixtureRequest) -> None:
    """Автоматически пропускает stage-зависимые тесты с понятной причиной, если стенд недоступен."""
    if not settings.stage_healthcheck:
        return

    node_path = request.node.path.as_posix()
    if "/tests/unit/" in node_path or "/tests/demoqa/" in node_path:
        return

    needs_stage_http = any(part in node_path for part in ("/tests/api/", "/tests/e2e/", "/tests/ui/"))
    needs_stage_db = settings.env == "stage" and any(part in node_path for part in ("/tests/db/", "/tests/e2e/"))

    if needs_stage_http:
        ok, reason = _probe_stage_http()
        if not ok:
            pytest.skip(f"Внешний HTTP-стенд Cinescope недоступен ({reason})")

    if needs_stage_db:
        ok, reason = _probe_stage_db()
        if not ok:
            pytest.skip(f"Внешняя БД PostgreSQL стенда Cinescope недоступна ({reason})")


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
