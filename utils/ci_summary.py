"""Генератор Markdown-сводки результатов Allure для $GITHUB_STEP_SUMMARY в GitHub Actions."""

from __future__ import annotations

import json
import os
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class SuiteSpec:
    """Описание тестовой джобы и соответствующего артефакта Allure."""

    artifact_dir: str
    title: str
    env_result_var: str


@dataclass
class SuiteCounts:
    """Счётчики статусов тестов одного набора."""

    passed: int = 0
    skipped: int = 0
    failed: int = 0
    broken: int = 0

    @property
    def total(self) -> int:
        return self.passed + self.skipped + self.failed + self.broken


SUITES: tuple[SuiteSpec, ...] = (
    SuiteSpec("allure-results-unit", "Unit & Static Checks (`lint-and-unit`)", "JOB_RESULT_UNIT"),
    SuiteSpec("allure-results-db-local", "PostgreSQL 16 (`db-local`)", "JOB_RESULT_DB"),
    SuiteSpec("allure-results-stage-api", "Stage API & E2E (`stage-api-e2e`)", "JOB_RESULT_STAGE_API"),
    SuiteSpec("allure-results-stage-ui", "Stage Playwright UI (`stage-ui`)", "JOB_RESULT_STAGE_UI"),
)

STATUS_BADGES: dict[str, str] = {
    "success": "✅ `success`",
    "failure": "❌ `failure`",
    "skipped": "⏭️ `skipped`",
    "cancelled": "🚫 `cancelled`",
}


def collect_suite_counts(results_dir: Path) -> SuiteCounts:
    """Собирает статистику по `*-result.json` с дедупликацией ретраев по `historyId`."""
    counts = SuiteCounts()
    if not results_dir.is_dir():
        return counts

    latest_by_key: dict[str, dict[str, Any]] = {}
    for result_path in sorted(results_dir.rglob("*-result.json")):
        try:
            payload = json.loads(result_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        if not isinstance(payload, dict):
            continue

        key = str(payload.get("historyId") or payload.get("uuid") or result_path.name)
        stop_ts = int(payload.get("stop") or 0)
        prev = latest_by_key.get(key)
        if prev is None or stop_ts >= int(prev.get("stop") or 0):
            latest_by_key[key] = payload

    for item in latest_by_key.values():
        status = str(item.get("status") or "").lower()
        if status == "passed":
            counts.passed += 1
        elif status == "skipped":
            counts.skipped += 1
        elif status == "failed":
            counts.failed += 1
        elif status == "broken":
            counts.broken += 1

    return counts


def build_markdown_summary(
    artifacts_root: Path,
    *,
    branch: str = "local",
    event_name: str = "push",
    pages_url: str = "https://sufferhuj.github.io/Cinescope/",
    job_results: dict[str, str] | None = None,
    pages_updated: bool = False,
) -> str:
    """Формирует Markdown-таблицу результатов прогона для GitHub Step Summary."""
    resolved_results = job_results or {}
    totals = SuiteCounts()
    rows: list[str] = []

    for spec in SUITES:
        raw_status = resolved_results.get(spec.env_result_var, "").lower()
        suite_counts = collect_suite_counts(artifacts_root / spec.artifact_dir)
        if not raw_status:
            raw_status = "success" if suite_counts.total > 0 else "skipped"
        badge = STATUS_BADGES.get(raw_status, f"`{raw_status}`")

        totals.passed += suite_counts.passed
        totals.skipped += suite_counts.skipped
        totals.failed += suite_counts.failed
        totals.broken += suite_counts.broken

        if raw_status == "skipped" and suite_counts.total == 0:
            rows.append(f"| {spec.title} | {badge} | — | — | — | — | — |")
        else:
            rows.append(
                f"| {spec.title} | {badge} | {suite_counts.passed} | {suite_counts.skipped} "
                f"| {suite_counts.failed} | {suite_counts.broken} | **{suite_counts.total}** |"
            )

    if event_name == "schedule" and pages_updated:
        mode = "Ночной регрессионный прогон по расписанию (Schedule + Stage)"
    elif pages_updated:
        mode = "Полный Stage + Offline прогон"
    else:
        mode = "Быстрый автономный прогон (Unit + Local DB)"
    pages_note = (
        f"🚀 **Живой Allure-отчёт обновлён по итогам полного прогона:** [{pages_url}]({pages_url})"
        if pages_updated
        else f"🛡️ **Живой Allure-отчёт защищён от перезаписи неполным push-прогоном:** [{pages_url}]({pages_url})"
    )

    lines = [
        "## Cinescope QA Automation — Сводка прогона",
        "",
        f"- **Ветка:** `{branch}` | **Триггер:** `{event_name}` | **Режим:** {mode}",
        "",
        "| Набор тестов | Статус джобы | Passed | XFailed / Skipped | Failed | Broken | Всего |",
        "| --- | :---: | :---: | :---: | :---: | :---: | :---: |",
        *rows,
        (
            f"| **Итого выполнено** | — | **{totals.passed}** | **{totals.skipped}** "
            f"| **{totals.failed}** | **{totals.broken}** | **{totals.total}** |"
        ),
        "",
        f"> {pages_note}",
        "",
    ]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    """CLI-точка входа для генерации сводки в stdout / $GITHUB_STEP_SUMMARY."""
    args = argv if argv is not None else sys.argv[1:]
    artifacts_root = Path(args[0]) if args else Path("allure-by-suite")

    job_results = {spec.env_result_var: os.getenv(spec.env_result_var, "") for spec in SUITES}
    stage_api_ran = job_results.get("JOB_RESULT_STAGE_API") in {"success", "failure"}
    stage_ui_ran = job_results.get("JOB_RESULT_STAGE_UI") in {"success", "failure"}
    event_name = os.getenv("GITHUB_EVENT_NAME", "local")
    pages_updated = (
        event_name != "pull_request"
        and job_results.get("JOB_RESULT_UNIT") == "success"
        and job_results.get("JOB_RESULT_DB") == "success"
        and stage_api_ran
        and stage_ui_ran
    )

    summary = build_markdown_summary(
        artifacts_root,
        branch=os.getenv("GITHUB_REF_NAME", "local"),
        event_name=event_name,
        job_results=job_results,
        pages_updated=pages_updated,
    )
    sys.stdout.write(summary)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
