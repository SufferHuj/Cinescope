"""UI-тесты регистрации и авторизации сервиса Cinescope (Page Object Model)."""

import allure
import pytest
from playwright.sync_api import Page

from entities.user import User
from ui_models import LoginPage, RegisterPage
from utils.data_generator import DataGenerator

pytestmark = pytest.mark.ui


@allure.epic("Cinescope UI")
@allure.feature("Authentication & Registration")
class TestAuthUI:
    """UI-сценарии регистрации, входа и навигации между формами аутентификации."""

    @allure.story("Регистрация нового пользователя")
    @pytest.mark.smoke
    def test_ui_user_registration_redirects_to_login_and_persists_user(
        self,
        page: Page,
        super_admin: User,
    ):
        """Успешная регистрация через UI перенаправляет на /login, показывает уведомление и создаёт запись в системе."""
        register_page = RegisterPage(page)
        login_page = LoginPage(page)

        full_name = DataGenerator.generation_random_name()
        email = DataGenerator.generation_random_email()
        password = DataGenerator.generation_random_password()

        register_page.open_register()
        register_page.register(full_name=full_name, email=email, password=password)

        try:
            login_page.expect_on_login_page()
            register_page.expect_email_confirmation_visible()

            created_user = super_admin.api.user_api.get_user(email, expected_status=200).json()
            assert created_user.get("email") == email
            assert created_user.get("fullName") == full_name
        finally:
            user_data = super_admin.api.user_api.get_user(email, expected_status=[200, 404]).json()
            if isinstance(user_data, dict) and user_data.get("id"):
                super_admin.api.user_api.clean_up_user(user_data["id"])

    @allure.story("Авторизация существующего пользователя")
    @pytest.mark.smoke
    def test_ui_login_valid_user_shows_profile_in_header(
        self,
        page: Page,
        common_user: User,
    ):
        """Вход с валидными учётными данными перенаправляет на главную и отображает кнопку 'Профиль'."""
        login_page = LoginPage(page)

        login_page.open_login()
        login_page.login(email=common_user.email, password=common_user.password)

        login_page.expect_url("")
        login_page.expect_authenticated()

    @allure.story("Негативные сценарии авторизации")
    @pytest.mark.negative
    def test_ui_login_invalid_password_keeps_guest_state(
        self,
        page: Page,
        common_user: User,
    ):
        """Вход с неверным паролем не авторизует пользователя и оставляет его на странице /login."""
        login_page = LoginPage(page)

        login_page.open_login()
        login_page.login(email=common_user.email, password="InvalidPassword999!")

        login_page.expect_on_login_page()
        login_page.expect_guest()

    @allure.story("Навигация между формами входа и регистрации")
    def test_ui_navigation_between_login_and_register(self, page: Page):
        """Переход по ссылкам между страницами /login и /register."""
        login_page = LoginPage(page)
        register_page = RegisterPage(page)

        login_page.open_login()
        login_page.go_to_register()
        register_page.expect_url(RegisterPage.PATH)

        register_page.go_to_login()
        login_page.expect_on_login_page()
