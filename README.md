# Cinescope

[![CI](https://github.com/SufferHuj/Cinescope/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/SufferHuj/Cinescope/actions/workflows/ci.yml)
[![Allure Report](https://img.shields.io/badge/Allure-Report-FF6C37)](https://sufferhuj.github.io/Cinescope/)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](pyproject.toml)

**English** · [Русский](#ru)

Automated tests for Cinescope, an online cinema platform, cover the REST API, PostgreSQL records, and browser workflows from registration to ticket purchase.

**Stack** — pytest, Requests, Pydantic, SQLAlchemy, PostgreSQL 16, Playwright, Docker.

## Test suites

| Suite | What it checks |
| --- | --- |
| [Unit](tests/unit/) | HTTP client, secret masking, and test data generation |
| [API](tests/api/) | Access control, service contracts, and error handling |
| [Database](tests/db/) | Uniqueness constraints, cascading deletes, and transactions |
| [E2E](tests/e2e/) | Database records after registration, review moderation, and payment via the API |
| [UI](tests/ui/) | Sign-in, catalog filters, review submission, and ticket purchases in Chromium |

## Project structure

pytest fixtures set up test data and sessions. Service clients send HTTP requests, repositories handle PostgreSQL access, and page objects encapsulate browser interactions.

```text
Cinescope/
├── api/                # HTTP client and service clients
├── api_models/         # Request and response models
├── db/                 # ORM models and repositories
├── ui_models/          # Playwright page objects
├── fixtures/           # Users, sessions, and test data
├── tests/              # Tests grouped by suite
├── utils/              # Data generators and reporting utilities
├── config.py           # Environment settings
└── conftest.py         # pytest fixtures, markers, and options
```

## Quick start

The unit tests run on Python 3.10 or later without Docker or access to external services.

```bash
git clone https://github.com/SufferHuj/Cinescope.git
cd Cinescope
python -m venv .venv
```

Activate the virtual environment with `source .venv/bin/activate` in Bash or Zsh, or `.\.venv\Scripts\Activate.ps1` in PowerShell. Then install the dependencies and run the tests.

```bash
python -m pip install -r requirements.txt
python -m pytest tests/unit -v
```

## Running tests

### Local database

Create a `.env` file in the project root and add `ENV=local`. Docker Compose starts PostgreSQL on port `5433` and [creates the schema](docker/init_db.sql) on first startup.

```bash
docker compose up -d --wait db
python -m pytest tests/db -n auto -v
```

The [`db` fixture](fixtures/db_fixtures.py) rolls back the transaction after each test. Data created through the API is cleaned up separately.

### Staging environment

The full suite requires access to the staging services and database. Set `ENV=stage` in `.env` and fill in `SUPER_ADMIN_*` and `DB_MOVIES_*` using [the example file](.env.example). For UI tests, install Chromium with `python -m playwright install chromium`.

```bash
python -m pytest -v                                  # All Cinescope tests
python -m pytest -m smoke -v                         # Smoke tests
python -m pytest tests/api tests/e2e -n 4 -v         # API and E2E tests
python -m pytest tests/ui --headed                   # UI tests in a visible browser
```

Run the separate DemoQA practice suite with `python -m pytest -m demoqa`.

## CI and reports

On every push to `main`, [GitHub Actions](.github/workflows/ci.yml) runs Ruff, mypy, unit tests, and local database tests. Scheduled runs and manual runs with `run_stage` enabled also include API, E2E, and UI tests. The [Allure report](https://sufferhuj.github.io/Cinescope/) updates after each full run.

If staging is unavailable, pytest marks the affected tests as `SKIPPED`. An unexpected pass on a test marked `xfail(strict=True)` fails the run.

When a UI test fails, the report includes a screenshot and a Playwright trace. The [HTTP client](api/client.py) does not mask sensitive data in these browser artifacts.

<details>
<summary>Local Allure report and code checks</summary>

Install the Allure CLI to view the report. Use `--seed` to set the initial seed for the test data generators.

```bash
python -m pytest tests/unit --seed=42 --alluredir=allure-results
allure serve allure-results
```

```bash
python -m ruff check .
python -m ruff format --check .
python -m mypy .
pre-commit run --all-files
```

</details>

<details>
<summary>Updating dependencies</summary>

Edit the dependencies in [pyproject.toml](pyproject.toml), then regenerate [requirements.txt](requirements.txt) with [uv](https://docs.astral.sh/uv/).

```bash
uv pip compile pyproject.toml --extra dev --universal --python-version 3.10 --no-annotate --output-file requirements.txt
```

</details>

[MIT License](LICENSE)

---

<a name="ru"></a>

[English](#cinescope) · **Русский**

Автотесты онлайн-кинотеатра Cinescope проверяют REST API, записи в PostgreSQL и сценарии в браузере от регистрации до покупки билета.

**Стек** — pytest, Requests, Pydantic, SQLAlchemy, PostgreSQL 16, Playwright, Docker.

## Что проверяется

| Набор | Основные проверки |
| --- | --- |
| [Unit](tests/unit/) | HTTP-клиент, маскировка секретов и генерация данных |
| [API](tests/api/) | Права доступа, контракты сервисов и обработка ошибок |
| [База данных](tests/db/) | Уникальность записей, каскадное удаление и транзакции |
| [E2E](tests/e2e/) | Записи в БД после регистрации, модерации отзыва и оплаты через API |
| [UI](tests/ui/) | Вход, фильтры каталога, публикация отзыва и покупка билета в Chromium |

## Структура проекта

Фикстуры pytest готовят данные и сессии. Клиенты сервисов выполняют HTTP-запросы, репозитории работают с PostgreSQL, а Page Objects описывают действия в браузере.

```text
Cinescope/
├── api/                # HTTP-клиент и клиенты сервисов
├── api_models/         # модели запросов и ответов
├── db/                 # ORM-модели и репозитории
├── ui_models/          # Page Objects для Playwright
├── fixtures/           # пользователи, сессии и тестовые данные
├── tests/              # тесты по уровням
├── utils/              # генераторы данных и работа с отчётами
├── config.py           # настройки окружений
└── conftest.py         # фикстуры, маркеры и параметры pytest
```

## Быстрый старт

Для модульных тестов достаточно Python 3.10 или новее. Docker и доступ к внешним сервисам не требуются.

```bash
git clone https://github.com/SufferHuj/Cinescope.git
cd Cinescope
python -m venv .venv
```

Активируйте окружение командой `source .venv/bin/activate` в Bash/Zsh или `.\.venv\Scripts\Activate.ps1` в PowerShell. Затем установите зависимости и запустите тесты.

```bash
python -m pip install -r requirements.txt
python -m pytest tests/unit -v
```

## Запуск тестов

### Локальная база данных

Создайте в корне проекта файл `.env` со строкой `ENV=local`. Docker Compose запустит PostgreSQL на порту `5433` и при первом старте [создаст схему](docker/init_db.sql).

```bash
docker compose up -d --wait db
python -m pytest tests/db -n auto -v
```

[Фикстура `db`](fixtures/db_fixtures.py) откатывает транзакцию после каждого теста. Данные, созданные через API, очищаются отдельно.

### Тестовый стенд

Для полного прогона нужен доступ к сервисам и базе стенда. В `.env` укажите `ENV=stage` и заполните `SUPER_ADMIN_*` и `DB_MOVIES_*` по [образцу](.env.example). Для UI-тестов установите Chromium командой `python -m playwright install chromium`.

```bash
python -m pytest -v                                  # все тесты Cinescope
python -m pytest -m smoke -v                         # основные сценарии
python -m pytest tests/api tests/e2e -n 4 -v         # API и E2E
python -m pytest tests/ui --headed                   # UI с окном браузера
```

Учебный набор DemoQA запускается отдельно командой `python -m pytest -m demoqa`.

## CI и отчёты

При каждом push в `main` [GitHub Actions](.github/workflows/ci.yml) запускает Ruff, mypy, модульные тесты и проверки локальной БД. По расписанию или при ручном запуске с `run_stage` добавляются API, E2E и UI. [Отчёт Allure](https://sufferhuj.github.io/Cinescope/) обновляется после полного прогона.

Если стенд недоступен, зависимые тесты получают статус `SKIPPED`. Неожиданный успех теста с `xfail(strict=True)` завершает прогон с ошибкой.

При падении UI-теста в отчёт попадают скриншот и трассировка Playwright. Маскировка данных в [HTTP-клиенте](api/client.py) на эти файлы не распространяется.

<details>
<summary>Локальный отчёт Allure и проверки кода</summary>

Для просмотра отчёта установите Allure CLI. Параметр `--seed` задаёт начальное значение для генераторов тестовых данных.

```bash
python -m pytest tests/unit --seed=42 --alluredir=allure-results
allure serve allure-results
```

```bash
python -m ruff check .
python -m ruff format --check .
python -m mypy .
pre-commit run --all-files
```

</details>

<details>
<summary>Обновление зависимостей</summary>

Измените зависимости в [pyproject.toml](pyproject.toml) и пересоберите [requirements.txt](requirements.txt) с помощью [uv](https://docs.astral.sh/uv/).

```bash
uv pip compile pyproject.toml --extra dev --universal --python-version 3.10 --no-annotate --output-file requirements.txt
```

</details>

[Лицензия MIT](LICENSE)
