"""Корневая конфигурация pytest и регистрация модулей фикстур."""

pytest_plugins = [
    "fixtures.base_fixtures",
    "fixtures.auth_fixtures",
    "fixtures.movies_fixtures",
    "fixtures.genres_fixtures",
    "fixtures.reviews_fixtures",
    "fixtures.payment_fixtures",
    "fixtures.db_fixtures",
    "fixtures.ui_fixtures",
]
