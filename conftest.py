"""Корневая конфигурация pytest: регистрация фикстур, воспроизводимый --seed и авто-маркировка слоёв."""

import os
import random

import pytest
from faker import Faker

from utils.data_generator import faker as global_faker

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


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption(
        "--seed",
        action="store",
        type=int,
        default=None,
        help="Фиксированный seed для генераторов random и Faker (для воспроизведения упавшего прогона).",
    )


def pytest_configure(config: pytest.Config) -> None:
    cli_seed = config.getoption("--seed")
    env_seed = os.environ.get("TEST_SEED")
    seed = cli_seed if cli_seed is not None else (int(env_seed) if env_seed else random.randint(1, 999_999))

    random.seed(seed)
    Faker.seed(seed)
    global_faker.seed_instance(seed)
    config._cinescope_seed = seed  # type: ignore[attr-defined]


def pytest_report_header(config: pytest.Config) -> str:
    seed = getattr(config, "_cinescope_seed", "unknown")
    return f"cinescope test data seed: {seed} (reproduce with: pytest --seed={seed})"


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    """Автоматически размечает тесты маркерами слоя и регрессии по расположению файла."""
    for item in items:
        path = item.path.as_posix()
        if "/tests/unit/" in path:
            item.add_marker(pytest.mark.unit)
        elif "/tests/api/" in path:
            item.add_marker(pytest.mark.api)
            item.add_marker(pytest.mark.regression)
        elif "/tests/db/" in path:
            item.add_marker(pytest.mark.db)
            item.add_marker(pytest.mark.regression)
        elif "/tests/e2e/" in path:
            item.add_marker(pytest.mark.e2e)
            item.add_marker(pytest.mark.regression)
        elif "/tests/ui/" in path:
            item.add_marker(pytest.mark.ui)
            item.add_marker(pytest.mark.regression)
        elif "/tests/demoqa/" in path:
            item.add_marker(pytest.mark.demoqa)
