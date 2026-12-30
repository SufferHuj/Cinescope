# Cinescope

[![CI](https://github.com/SufferHuj/Cinescope/actions/workflows/ci.yml/badge.svg?branch=vb1)](https://github.com/SufferHuj/Cinescope/actions/workflows/ci.yml)
[![Allure Report](https://img.shields.io/badge/Allure-Report-FF6C37)](https://sufferhuj.github.io/Cinescope/)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](pyproject.toml)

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

При каждом push в `vb1` [GitHub Actions](.github/workflows/ci.yml) запускает Ruff, mypy, модульные тесты и проверки локальной БД. По расписанию или при ручном запуске с `run_stage` добавляются API, E2E и UI. [Отчёт Allure](https://sufferhuj.github.io/Cinescope/) обновляется после полного прогона.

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
