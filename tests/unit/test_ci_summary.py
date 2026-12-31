"""Unit-тесты генератора Markdown-сводки CI ($GITHUB_STEP_SUMMARY)."""

import json
from pathlib import Path

import allure
import pytest

from utils.ci_summary import build_markdown_summary, collect_suite_counts

pytestmark = pytest.mark.unit


@allure.epic("Framework Unit Tests")
@allure.feature("CI Summary Generator")
class TestCiSummaryUnit:
    """Проверки агрегации результатов Allure и генерации Markdown для GitHub Step Summary."""

    def test_collect_suite_counts_deduplicates_retries_by_history_id(self, tmp_path: Path):
        """При ретрае одного теста учитывается только финальная попытка с наибольшим timestamp stop."""
        suite_dir = tmp_path / "allure-results-unit"
        suite_dir.mkdir()

        # Попытка 1 (failed), затем попытка 2 (passed) того же теста + отдельный skipped (xfail) тест
        (suite_dir / "1-result.json").write_text(
            json.dumps({"historyId": "test-a", "status": "failed", "stop": 1000}),
            encoding="utf-8",
        )
        (suite_dir / "2-result.json").write_text(
            json.dumps({"historyId": "test-a", "status": "passed", "stop": 2000}),
            encoding="utf-8",
        )
        (suite_dir / "3-result.json").write_text(
            json.dumps({"historyId": "test-b", "status": "skipped", "stop": 1500}),
            encoding="utf-8",
        )

        counts = collect_suite_counts(suite_dir)
        assert counts.passed == 1
        assert counts.skipped == 1
        assert counts.failed == 0
        assert counts.broken == 0
        assert counts.total == 2

    def test_build_markdown_summary_marks_skipped_stage_and_pages_protection(self, tmp_path: Path):
        """Для обычного push-прогона Stage-джобы отмечены skipped, а Pages — защищённым от перезаписи."""
        unit_dir = tmp_path / "allure-results-unit"
        db_dir = tmp_path / "allure-results-db-local"
        unit_dir.mkdir()
        db_dir.mkdir()

        (unit_dir / "u1-result.json").write_text(
            json.dumps({"uuid": "u1", "status": "passed", "stop": 10}),
            encoding="utf-8",
        )
        (db_dir / "d1-result.json").write_text(
            json.dumps({"uuid": "d1", "status": "passed", "stop": 20}),
            encoding="utf-8",
        )

        markdown = build_markdown_summary(
            tmp_path,
            branch="main",
            event_name="push",
            job_results={
                "JOB_RESULT_UNIT": "success",
                "JOB_RESULT_DB": "success",
                "JOB_RESULT_STAGE_API": "skipped",
                "JOB_RESULT_STAGE_UI": "skipped",
            },
            pages_updated=False,
        )

        assert "Быстрый автономный прогон (Unit + Local DB)" in markdown
        assert "| **Итого выполнено** | — | **2** | **0** | **0** | **0** | **2** |" in markdown
        assert "защищён от перезаписи неполным push-прогоном" in markdown

    def test_build_markdown_summary_formats_scheduled_nightly_regression(self, tmp_path: Path):
        """Для ночного запуска по расписанию (schedule) отображается режим Schedule + обновление Pages."""
        markdown = build_markdown_summary(
            tmp_path,
            branch="main",
            event_name="schedule",
            job_results={
                "JOB_RESULT_UNIT": "success",
                "JOB_RESULT_DB": "success",
                "JOB_RESULT_STAGE_API": "success",
                "JOB_RESULT_STAGE_UI": "success",
            },
            pages_updated=True,
        )

        assert "Ночной регрессионный прогон по расписанию (Schedule + Stage)" in markdown
        assert "Живой Allure-отчёт обновлён по итогам полного прогона" in markdown
