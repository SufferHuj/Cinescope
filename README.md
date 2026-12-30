# Cinescope Tests

[![CI](https://github.com/SufferHuj/Cinescope/actions/workflows/ci.yml/badge.svg)](https://github.com/SufferHuj/Cinescope/actions/workflows/ci.yml)
[![Allure Report](https://img.shields.io/badge/Allure_Report-GitHub_Pages-FF6C37)](https://sufferhuj.github.io/Cinescope/)

Автотесты онлайн-кинотеатра **Cinescope** проверяют REST API, данные в PostgreSQL и пользовательские сценарии в браузере. Модульные тесты фреймворка и проверки локальной БД можно запустить без доступа к стенду.

**Стек** — Python 3.10+, pytest, Requests, Pydantic, SQLAlchemy, PostgreSQL 16, Playwright, Docker, GitHub Actions и Allure.

## Архитектура и уровни тестирования

| Набор | Что проверяется |
| --- | --- |
| [Unit](tests/unit/) | HTTP-клиент, маскировка секретов, валидация и генерация данных |
| [API](tests/api/) | Контракты сервисов, права доступа, обработка неверных данных и бизнес-правила |
| [База данных](tests/db/) | Ограничения уникальности, каскадное удаление и транзакции |
| [E2E](tests/e2e/) | Соответствие записей в PostgreSQL результатам регистрации, модерации отзывов и оплаты через API |
| [UI](tests/ui/) | Вход, фильтрация каталога, публикация отзыва и покупка билета в Chromium |

Фикстуры pytest готовят пользователей, данные и сессии для тестовых сценариев. Клиенты API выполняют HTTP-запросы, репозитории отвечают за доступ к БД, а Page Objects описывают действия на страницах.

[Фикстура `db`](fixtures/db_fixtures.py) объединяет репозитории в одной сессии SQLAlchemy и откатывает транзакцию после теста. Данные, созданные через API, очищаются отдельно.

## Структура проекта

```text
api/              HTTP-клиент и клиенты сервисов
api_models/       модели запросов и ответов Pydantic
db/               подключение, ORM-модели и репозитории
ui_models/        Page Objects для Playwright
fixtures/         подготовка окружения и тестовых данных
utils/            генераторы данных, работа с артефактами и сводка CI
tests/            тесты по уровням
config.py         настройки окружений
conftest.py       подключение фикстур, маркеры pytest и параметр --seed
```

## Установка и быстрый старт

```bash
git clone https://github.com/SufferHuj/Cinescope.git
cd Cinescope
python -m venv .venv
```

Активируйте окружение командой `source .venv/bin/activate` в Bash/Zsh или `.\.venv\Scripts\Activate.ps1` в PowerShell. Установите зависимости и запустите модульные тесты фреймворка.

```bash
python -m pip install -r requirements.txt
pytest -m unit -v
```

<details>
<summary>Обновление зависимостей</summary>

Измените зависимости в [pyproject.toml](pyproject.toml) и пересоберите [requirements.txt](requirements.txt) с помощью [uv](https://docs.astral.sh/uv/).

```bash
uv pip compile pyproject.toml --extra dev --universal --python-version 3.10 --no-annotate --output-file requirements.txt
```

</details>

## Запуск тестов

### Локальная база данных

Запустите PostgreSQL через Docker Compose. При первом старте контейнера [SQL-скрипт](docker/init_db.sql) создаёт схему и заполняет справочник жанров. По умолчанию база доступна на порту `5433`.

```bash
docker compose up -d --wait db
```

Для локального запуска укажите `ENV=local` в файле `.env` в корне проекта. Другие параметры при стандартных настройках Docker Compose не нужны.

```bash
pytest -m db -n auto -v
```

### Тестовый стенд

Для полного прогона нужен доступ к стенду и его БД. Используйте [`.env.example`](.env.example) как шаблон для `.env`. Укажите `ENV=stage`, заполните `SUPER_ADMIN_*` и `DB_MOVIES_*`. Для UI-тестов установите Chromium командой `python -m playwright install chromium`.

```bash
pytest -v                                     # все тесты Cinescope
pytest -m smoke -v                            # основные сценарии
pytest -m "(api or e2e) and not ui" -n 4 -v   # API и E2E в четыре процесса
pytest -m ui -v                               # UI в фоновом режиме
pytest -m ui --headed                         # UI с видимым окном браузера
```

Чтобы повторить генерацию тестовых данных, передайте значение `seed` из заголовка предыдущего запуска, например `pytest -m api --seed=482910`.

Учебные тесты DemoQA запускаются отдельно командой `pytest -m demoqa`.

## CI и отчёты

[GitHub Actions](.github/workflows/ci.yml) при каждом push в `vb1` запускает Ruff, mypy, модульные тесты и тесты с локальной базой PostgreSQL. По расписанию или при ручном запуске с `run_stage` добавляются API, E2E и UI. После полного прогона обновляется [Allure Report](https://sufferhuj.github.io/Cinescope/).

Если стенд недоступен, зависимые тесты получают статус `SKIPPED`. Для известных дефектов используется `xfail(strict=True)`. Неожиданный успех такого теста (`XPASS(strict)`) приводит к ошибке прогона и требует проверки маркера.

При падении UI-теста к отчёту прикладываются скриншот и трассировка Playwright. [HTTP-клиент](api/client.py) маскирует чувствительные поля в логах и HTTP-вложениях. На артефакты браузера эта маскировка не распространяется.

<details>
<summary>Локальный отчёт Allure и проверки кода</summary>

Для просмотра отчёта установите Allure CLI. Чтобы собрать отчёт без доступа к стенду, запустите модульные тесты.

```bash
pytest -m unit --alluredir=allure-results
allure serve allure-results
```

```bash
ruff check .
ruff format --check .
mypy .
pre-commit install
pre-commit run --all-files
```

</details>

[Лицензия MIT](LICENSE)
