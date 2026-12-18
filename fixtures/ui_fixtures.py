"""Фикстуры Playwright для UI-тестов с поддержкой headless/CI и сохранением артефактов только при падении."""

import json
import re
from collections.abc import Generator
from typing import Any

import allure
import pytest
from playwright.sync_api import Browser, BrowserContext, Page, Route, sync_playwright

from config import settings
from entities.user import User
from utils.tools import Tools


@pytest.hookimpl(hookwrapper=True, tryfirst=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo[Any]) -> Generator[None, Any, None]:
    """Сохраняет результат фаз setup/call на объекте теста для условного сохранения скриншота и trace."""
    outcome = yield
    report = outcome.get_result()
    setattr(item, f"rep_{report.when}", report)


def _is_test_failed(node: pytest.Item) -> bool:
    rep_setup = getattr(node, "rep_setup", None)
    rep_call = getattr(node, "rep_call", None)
    return bool((rep_setup and rep_setup.failed) or (rep_call and rep_call.failed))


def _safe_artifact_name(node_name: str) -> str:
    return re.sub(r"[^a-zA-Z0-9_.-]+", "_", node_name)[:80]


@pytest.fixture(scope="session")
def browser(pytestconfig: pytest.Config) -> Generator[Browser, None, None]:
    """Запускает Chromium один раз на сессию (headless управляется через UI_HEADLESS или --headed)."""
    headed_cli = False
    try:
        headed_cli = bool(pytestconfig.getoption("--headed"))
    except ValueError:
        headed_cli = False

    headless = False if headed_cli else settings.ui_headless

    with sync_playwright() as playwright:
        playwright.selectors.set_test_id_attribute("data-qa-id")
        launched_browser = playwright.chromium.launch(
            headless=headless,
            slow_mo=settings.ui_slow_mo,
        )
        yield launched_browser
        launched_browser.close()


@pytest.fixture(scope="function")
def context(browser: Browser, request: pytest.FixtureRequest) -> Generator[BrowserContext, None, None]:
    """Изолированный BrowserContext на каждый тест. Сохраняет trace.zip только при падении теста."""
    browser_context = browser.new_context(viewport={"width": 1440, "height": 900})
    browser_context.tracing.start(screenshots=True, snapshots=True, sources=True)
    browser_context.set_default_timeout(settings.ui_timeout)

    yield browser_context

    if _is_test_failed(request.node):
        safe_name = _safe_artifact_name(request.node.name)
        trace_path = Tools.files_dir("playwright_trace", f"trace_{safe_name}_{Tools.get_timestamp()}.zip")
        browser_context.tracing.stop(path=str(trace_path))
        allure.attach.file(
            str(trace_path),
            name="playwright_trace.zip",
            extension="zip",
        )
    else:
        browser_context.tracing.stop()

    browser_context.close()


@pytest.fixture(scope="function")
def page(context: BrowserContext, request: pytest.FixtureRequest) -> Generator[Page, None, None]:
    """Страница браузера. При падении теста автоматически делает скриншот и прикрепляет его к Allure."""
    browser_page = context.new_page()
    yield browser_page

    if _is_test_failed(request.node) and not browser_page.is_closed():
        safe_name = _safe_artifact_name(request.node.name)
        screenshot_path = Tools.files_dir("screenshots", f"fail_{safe_name}_{Tools.get_timestamp()}.png")
        png_bytes = browser_page.screenshot(path=str(screenshot_path), full_page=True)
        allure.attach(
            png_bytes,
            name="failure_screenshot",
            attachment_type=allure.attachment_type.PNG,
        )

    if not browser_page.is_closed():
        browser_page.close()


@pytest.fixture(scope="function")
def authenticated_page(context: BrowserContext, page: Page, common_user: User) -> Page:
    """Страница Playwright с мгновенной авторизацией через API (без прохождения UI-формы `/login`).

    Фронтенд Cinescope хранит `accessToken` только в in-memory замыкании JS и при каждом
    открытии страницы (`page.goto`) запрашивает сессию через `GET /refresh-tokens`.
    Перехват этого запроса и возврат реального API-ответа логина `common_user` позволяет
    напрямую открывать любые защищённые страницы (`/movies/{id}`, `/payment`, `/profile`)
    уже авторизованным пользователем.
    """
    session_payload = common_user.api.auth_api.login_payload
    if session_payload is None:
        common_user.api.auth_api.authenticate(common_user.creds)
        session_payload = common_user.api.auth_api.login_payload

    assert session_payload is not None, "Не удалось получить payload сессии для authenticated_page"
    ui_origin = settings.ui_base_url.rstrip("/")
    cors_headers = {
        "Access-Control-Allow-Origin": ui_origin,
        "Access-Control-Allow-Credentials": "true",
        "Access-Control-Allow-Methods": "GET, OPTIONS",
        "Access-Control-Allow-Headers": "Content-Type, Authorization",
    }
    serialized_body = json.dumps(session_payload)

    def _fulfill_refresh_tokens(route: Route) -> None:
        if route.request.method == "OPTIONS":
            route.fulfill(status=204, headers=cors_headers)
            return
        route.fulfill(
            status=200,
            content_type="application/json",
            headers=cors_headers,
            body=serialized_body,
        )

    context.route("**/refresh-tokens*", _fulfill_refresh_tokens)
    return page
