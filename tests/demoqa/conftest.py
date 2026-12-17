"""Автоматическая маркировка всех учебных тестов demoqa.com маркером @pytest.mark.demoqa."""

import pytest


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    for item in items:
        if "/tests/demoqa/" in item.path.as_posix():
            item.add_marker(pytest.mark.demoqa)
