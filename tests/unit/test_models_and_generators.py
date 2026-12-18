"""Unit-тесты Pydantic-моделей, валидаторов, генераторов и изоляции seed по воркерам."""

import string
from datetime import datetime

import allure
import pytest
from pydantic import ValidationError

from api_models.auth_model import RegisterUserRequest, RegisterUserResponse
from api_models.movie_model import GetMovieResponse, MovieFilterParams
from config import Settings
from conftest import _compute_worker_seed
from constants import Roles
from fixtures.base_fixtures import _probe_stage_http
from utils.data_generator import DataGenerator

pytestmark = pytest.mark.unit


@allure.epic("Framework Unit Tests")
@allure.feature("Pydantic Contracts, Config & Data Seed")
class TestModelsAndGeneratorsUnit:
    """Модульные проверки контрактных моделей, настроек и утилит генерации данных."""

    def test_register_user_request_serializes_roles_to_strings(self):
        """Поле roles сериализуется из Enum в список строк при model_dump."""
        req = RegisterUserRequest(
            email="qa.user@example.com",
            fullName="Ivan Petrov",
            password="Password123!",
            passwordRepeat="Password123!",
            roles=[Roles.USER, Roles.ADMIN],
        )

        dumped = req.model_dump(exclude_unset=True)
        assert dumped["roles"] == ["USER", "ADMIN"]

    def test_register_user_request_rejects_mismatched_passwords(self):
        """Валидатор RegisterUserRequest отклоняет несовпадающие пароли."""
        with pytest.raises(ValidationError, match="Пароли не совпадают"):
            RegisterUserRequest(
                email="qa.user@example.com",
                fullName="Ivan Petrov",
                password="Password123!",
                passwordRepeat="Different123!",
            )

    def test_movie_filter_params_rejects_inverted_price_range(self):
        """Валидатор MovieFilterParams отклоняет minPrice > maxPrice."""
        with pytest.raises(ValidationError, match="Минимальная цена не может быть больше максимальной"):
            MovieFilterParams(minPrice=500, maxPrice=100)

    def test_iso_datetime_parsed_in_response_models(self):
        """Строка ISO 8601 с суффиксом Z парсится в datetime в моделях ответов."""
        user_resp = RegisterUserResponse(
            id="f47ac10b-58cc-4372-a567-0e02b2c3d479",
            email="qa@example.com",
            fullName="QA Engineer",
            roles=[Roles.USER],
            createdAt="2026-12-17T10:25:38.538Z",
        )
        movie_resp = GetMovieResponse(
            id=101,
            name="Interstellar",
            description="Sci-Fi",
            price=350,
            genreId=3,
            createdAt="2026-12-17T10:25:38.538Z",
        )

        assert isinstance(user_resp.createdAt, datetime)
        assert isinstance(movie_resp.createdAt, datetime)

    def test_password_generator_always_satisfies_complexity_policy(self):
        """Каждый сгенерированный пароль имеет длину >= 8, заглавную, строчную букву и цифру."""
        for _ in range(50):
            pwd = DataGenerator.generation_random_password()
            assert len(pwd) >= 8
            assert any(ch in string.ascii_uppercase for ch in pwd)
            assert any(ch in string.ascii_lowercase for ch in pwd)
            assert any(ch in string.digits for ch in pwd)

    def test_settings_switches_db_target_between_stage_and_local(self):
        """Профиль ENV=local переключает active_db_* на локальный контейнер PostgreSQL."""
        local_cfg = Settings(
            ENV="local",
            DB_MOVIES_HOST="remote.stage.example",
            LOCAL_DB_HOST="127.0.0.1",
            LOCAL_DB_PORT=5433,
            LOCAL_DB_NAME="cinescope_local",
        )
        stage_cfg = Settings(
            ENV="stage",
            DB_MOVIES_HOST="remote.stage.example",
            DB_MOVIES_PORT=5432,
            DB_MOVIES_NAME="stage_movies",
        )

        assert local_cfg.active_db_host == "127.0.0.1"
        assert local_cfg.active_db_port == 5433
        assert local_cfg.active_db_name == "cinescope_local"

        assert stage_cfg.active_db_host == "remote.stage.example"
        assert stage_cfg.active_db_port == 5432
        assert stage_cfg.active_db_name == "stage_movies"

    def test_stage_http_probe_handles_network_failure_gracefully(self, mocker):
        """Health-check стенда возвращает (False, причина) при сетевой ошибке вместо падения."""
        import requests

        _probe_stage_http.cache_clear()
        mocker.patch("fixtures.base_fixtures.requests.get", side_effect=requests.ConnectionError("Host unreachable"))

        ok, reason = _probe_stage_http()
        _probe_stage_http.cache_clear()

        assert ok is False
        assert "ConnectionError" in reason

    def test_compute_worker_seed_offsets_xdist_workers(self):
        """Параллельные воркеры pytest-xdist получают детерминированные непересекающиеся seed."""
        seeds = {
            _compute_worker_seed(42, "master"),
            _compute_worker_seed(42, "gw0"),
            _compute_worker_seed(42, "gw1"),
            _compute_worker_seed(42, "gw2"),
        }
        assert len(seeds) == 4
        assert _compute_worker_seed(42, "master") == 42
        assert _compute_worker_seed(42, "gw0") == 10_042
        assert _compute_worker_seed(42, "gw1") == 20_042
