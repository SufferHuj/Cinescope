# Cinescope — QA Automation Framework (API • Database • UI • E2E)

[![CI](https://github.com/SufferHuj/Cinescope/actions/workflows/ci.yml/badge.svg)](https://github.com/SufferHuj/Cinescope/actions/workflows/ci.yml)
[![Allure Report](https://img.shields.io/badge/Live_Allure_Report-GitHub_Pages-FF6C37?logo=qameta&logoColor=white)](https://sufferhuj.github.io/Cinescope/)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Pytest](https://img.shields.io/badge/Pytest-8.3-0A9EDC?logo=pytest&logoColor=white)](https://docs.pytest.org/)
[![Playwright](https://img.shields.io/badge/Playwright-Python-2EAD33?logo=playwright&logoColor=white)](https://playwright.dev/python/)
[![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0-D71F00)](https://www.sqlalchemy.org/)
[![Pydantic](https://img.shields.io/badge/Pydantic-v2-E92063)](https://docs.pydantic.dev/)
[![Code Style: Ruff](https://img.shields.io/badge/code%20style-ruff-000000.svg)](https://github.com/astral-sh/ruff)
[![Checked with mypy](https://www.mypy-lang.org/static/mypy_badge.svg)](https://mypy-lang.org/)
[![pre-commit](https://img.shields.io/badge/pre--commit-enabled-brightgreen?logo=pre-commit)](https://pre-commit.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Многоуровневый фреймворк автоматизации тестирования веб-сервиса онлайн-кинотеатра **Cinescope** (микросервисы `Auth`, `Movies / Genres / Reviews`, `Payments`, БД `PostgreSQL` и веб-интерфейс на `React`).

---

## Ключевые инженерные решения

- **4 уровня тестирования** в единой архитектуре:
  1. **Unit (`tests/unit/`)** — самопроверка фреймворка без сети и БД (`< 0.1 с`): маскировка секретов, HTTP-клиент с моками, Pydantic-валидаторы, генераторы данных, переключение профилей окружений.
  2. **Database (`tests/db/`)** — прямое тестирование таблиц, ограничений целостности (`UNIQUE`, `FK ON DELETE CASCADE`) и транзакций через доменные репозитории на **SQLAlchemy 2.0**. Работает как против `stage`, так и полностью автономно в локальном **Docker PostgreSQL 16**.
  3. **REST API (`tests/api/`)** — контрактное и функциональное тестирование 3 микросервисов с валидацией схем через **Pydantic v2** и проверкой ролевой модели (`GUEST`, `USER`, `ADMIN`, `SUPER_ADMIN`).
  4. **E2E & UI (`tests/e2e/`, `tests/ui/`)** — сквозные тесты консистентности **API ↔ PostgreSQL** и браузерные сценарии на **Playwright** (Page Object Model поверх `data-qa-id`, мгновенная API-авторизация `authenticated_page` без прохождения `/login`, инъекция сбоев и мокирование сети через `page.route`, управление временем браузера `page.clock`).
- **Независимость от внешнего стенда**: профили `ENV=local|stage` (`pydantic-settings`). На каждый push в GitHub Actions запускаются `ruff`, `unit` и `db` на локальном контейнере PostgreSQL со схемой стенда; при недоступности внешнего `stage` срабатывает session health-check с информативным `SKIPPED` вместо лавины `ConnectionError`.
- **Безопасность и наблюдаемость**: автоматическая рекурсивная маскировка `Authorization`, `Cookie`, паролей, JWT-токенов и номеров карт в консольных curl-логах и вложениях **Allure**; скриншоты и `trace.zip` Playwright сохраняются и прикрепляются к отчёту **только при падении теста**.
- **Скорость и параллелизм**: session-аутентификация администратора с защитой от гонки записи токенов между воркерами `pytest-xdist` сократила время прогона API-сьюта со **150 с до ~38 с** (`-n 4`), а все фикстуры и тесты гарантированно очищают созданные данные в `teardown`.
- **Воспроизводимость**: каждый запуск фиксирует и выводит в заголовок сессии `seed` для `random` и `Faker` (`pytest --seed=<N>`).

---

## Архитектура проекта

```mermaid
flowchart TB
    subgraph Suites["Тестовые наборы (tests/)"]
        UNIT["unit/ (18 тестов)\nМоки, валидаторы, маскировка, seed, CI-сводка"]
        API["api/ (83 теста)\nAuth, Users, Movies, Genres, Reviews, Payments"]
        DB["db/ (25 тестов)\nCRUD, UNIQUE, транзакции счетов"]
        E2E["e2e/ (4 теста)\nКонсистентность API ↔ PostgreSQL"]
        UI["ui/ (15 тестов)\nPlaywright POM, API-auth, page.route"]
    end

    subgraph Core["Ядро фреймворка"]
        CFG["config.py\nPydantic Settings (ENV=local|stage)"]
        REQ["custom_requester/\nТаймауты, маскировка секретов, Allure steps"]
        APIM["api/ + api_models/\nApiManager & Pydantic v2 контракты"]
        DBM["db_requester/ + db_models/\nSQLAlchemy 2.0 DeclarativeBase & Domain Helpers"]
        UIM["ui_models/\nBase, Login, Register, Movies, Payment, Profile"]
        FIX["fixtures/\nРолевые сессии, авто-teardown, health-check"]
    end

    Suites --> FIX
    API & E2E --> APIM --> REQ --> CFG
    DB & E2E --> DBM --> CFG
    UI --> UIM --> CFG
```

### Структура репозитория

```text
Cinescope/
├── .github/workflows/ci.yml      # CI: lint/mypy + unit + local DB + Stage E2E (manual & 3-day cron)
├── api/                          # API-клиенты сервисов и фасад ApiManager
├── api_models/                   # Pydantic v2 модели запросов и ответов
├── custom_requester/             # Базовый HTTP-клиент (логирование, маскировка, Allure)
├── db_models/                    # SQLAlchemy 2.0 ORM-модели (единый DeclarativeBase)
├── db_requester/                 # Ленивый Engine и модульные DB-хелперы по доменам
├── docker/init_db.sql            # DDL-схема БД Cinescope (8 таблиц, Enum, FK) и seed жанров
├── entities/                     # Бизнес-сущность User (креды + изолированная HTTP-сессия)
├── fixtures/                     # Модульные фикстуры pytest (auth, db, ui, доменные данные)
├── resources/                    # Тестовые реквизиты карт и адаптеры учётных данных
├── tests/
│   ├── unit/                     # Модульные тесты самого фреймворка (без сети и БД)
│   ├── api/                      # Контрактные, функциональные и RBAC API-тесты
│   ├── db/                       # Интеграционные тесты слоя PostgreSQL
│   ├── e2e/                      # Сквозные тесты консистентности API ↔ PostgreSQL
│   ├── ui/                       # UI-тесты Cinescope на Playwright
│   └── demoqa/                   # Отдельный изолированный учебный набор (-m demoqa)
├── ui_models/                    # Page Object Model веб-интерфейса Cinescope
├── utils/                        # Генераторы тестовых данных и работа с путями артефактов
├── config.py                     # Централизованная конфигурация окружений
├── conftest.py                   # Регистрация плагинов, --seed и авто-маркировка слоёв
├── docker-compose.yml            # Локальный PostgreSQL 16 для автономного запуска DB-тестов
├── Dockerfile                    # Контейнер на базе официального образа Playwright Python
├── .pre-commit-config.yaml       # Локальные git-хуки (ruff, mypy, защита от коммита .env/ключей)
└── pyproject.toml                # Зависимости и настройки pytest / ruff / mypy
```

---

## Быстрый старт

### 1. Установка окружения

```bash
git clone https://github.com/SufferHuj/Cinescope.git
cd Cinescope

python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# Linux / macOS:
source .venv/bin/activate

pip install -r requirements.txt
python -m playwright install chromium
```

### 2. Режим А — Автономный запуск (без доступа к внешнему стенду)

Для локальной проверки кода, unit-тестов и всех DB-тестов достаточно Docker:

```bash
docker compose up -d db

# Linux / macOS:
ENV=local STAGE_HEALTHCHECK=false pytest -m "unit or db" -n auto -v

# Windows PowerShell:
$env:ENV="local"; $env:STAGE_HEALTHCHECK="false"; pytest -m "unit or db" -n auto -v
```

### 3. Режим Б — Полный запуск против Stage-стенда

Скопируйте [`.env.example`](.env.example) в `.env` и укажите учётные данные стенда (`SUPER_ADMIN_*` и `DB_MOVIES_*`):

```bash
# Все тесты Cinescope (145 тестов; учебный набор demoqa исключён по умолчанию)
pytest -v

# Быстрый кросс-уровневый Smoke-набор
pytest -m smoke -v

# Параллельный запуск API + API↔DB E2E в 4 потока (~40 сек)
pytest -m "api or e2e" -n 4 -v

# UI-тесты Cinescope (headless по умолчанию; с окном браузера — добавьте UI_HEADLESS=false)
pytest -m ui -v

# Повторить прогон с конкретным seed данных из лога
pytest -m api --seed=482910

# Отдельный запуск изолированного песочного набора demoqa.com
pytest -m demoqa -v
```

### 4. Генерация Allure-отчёта и проверка качества кода

> **Живой Allure-отчёт последнего CI-прогона доступен онлайн:** [https://sufferhuj.github.io/Cinescope/](https://sufferhuj.github.io/Cinescope/)

```bash
# Запуск с сохранением результатов Allure
pytest -m "unit or api or e2e or ui" --alluredir=allure-results
allure serve allure-results

# Линтинг, проверка форматирования и статическая проверка типов
ruff check .
ruff format --check .
mypy .

# Установка и ручной прогон git-хуков pre-commit
pre-commit install
pre-commit run --all-files
```

---

## Матрица тестового покрытия

| Сервис / Слой | Покрытые эндпоинты и сценарии | Роли / Режимы | Позитив | Негатив / Границы | Кол-во |
| --- | --- | --- | :---: | :---: | :---: |
| **Auth API** | `POST /register`, `POST /login` | `GUEST`, `USER` | ✅ | `400`, `401`, `409` (дубликат email, mismatch и слабый пароль) | 8 |
| **User API** | `GET /user`, `GET /user/{id}`, `POST /user`, `PATCH /user/{id}`, `DELETE /user/{id}` | `USER`, `ADMIN`, `SUPER_ADMIN` | ✅ | `400` (`BUG-06`), `403`, `404` (`BUG-01`), пагинация | 11 |
| **Movies API** | `GET /movies` (фильтры цен/локаций/жанров), `GET /movies/{id}`, `POST`, `PATCH`, `DELETE` | `USER`, `ADMIN`, `SUPER_ADMIN` | ✅ | `403` RBAC по ролям, `404` | 14 |
| **Genres API** | `GET /genres`, `GET /genres/{id}`, `POST /genres`, `DELETE /genres/{id}` | `GUEST`, `USER`, `ADMIN`, `SUPER_ADMIN` | ✅ | `400` (`BUG-04`), `401`, `403` RBAC, `404` | 13 |
| **Reviews API** | `GET`, `POST`, `PUT /movies/{id}/reviews`, `PATCH .../hide/{uid}`, `PATCH .../show/{uid}` | `GUEST`, `USER`, `SUPER_ADMIN` | ✅ | `400` (`BUG-02`, `BUG-03`), `401`, `404`, `409` | 15 |
| **Payment API** | `POST /create`, `GET /user`, `GET /user/{id}`, `GET /find-all` | `GUEST`, `USER`, `ADMIN`, `SUPER_ADMIN` | ✅ | `400` (невалидная карта и пагинация), `401`, `403` (`BUG-05`), `404` | 22 |
| **PostgreSQL DB** | CRUD, `UNIQUE`, фильтрация, каскады и транзакции (`users`, `movies`, `genres`, `reviews`, `payments`, `accounts`) | `local` Docker / `stage` DB | ✅ | `IntegrityError` дубликата email, нехватка баланса при переводе | 25 |
| **E2E (API ↔ DB)** | Регистрация (хеш пароля в БД), жизненный цикл фильма, модерация отзыва, запись платежа | `API` + `PostgreSQL` | ✅ | Проверка отсутствия plain-пароля и синхронного удаления | 4 |
| **Cinescope UI** | Регистрация/логин, фильтры каталога (Radix Select), цикл отзыва UI↔API, покупка билета UI↔API+Профиль, моки и fault injection (`page.route`) | Headless Chromium (`data-qa-id`, `authenticated_page`) | ✅ | Неверный пароль, гостевой доступ к отзывам, `HTTP 500` шлюза оплаты, `BUG-07` | 15 |
| **Framework Unit** | Маскировка секретов, `CustomRequester`, `AuthAPI`, Pydantic-валидаторы, сложность паролей, health-check, xdist `--seed`, CI-сводка | Offline (`pytest-mock`) | ✅ | `ValidationError`, `UnexpectedStatusCodeError`, `ConnectionError` | 18 |

---

## Найденные дефекты стенда (зафиксированы через `xfail(strict=True)`)

Все обнаруженные на стенде расхождения с REST/бизнес-контрактом оформлены строгими тестами с `strict=True`: как только баг будет исправлен на бэкенде, тест перейдёт в `XPASS` и сигнализирует в CI о необходимости снять маркер.

| ID | Компонент | Ожидаемое поведение | Фактическое поведение на стенде | Автотест |
| --- | --- | --- | --- | --- |
| **BUG-01** | `User API` | `GET /user/{uuid}` несуществующего пользователя возвращает `404 Not Found` | Возвращает `200 OK` с пустым телом `{}` | `TestUserAPI::test_get_user_not_found` |
| **BUG-02** | `Reviews API` | `POST /movies/{id}/reviews` отклоняет рейтинг вне диапазона `1..5` кодом `400 Bad Request` | Принимает `rating: 0` и `rating: 7` с кодом `201 Created` | `TestReviewsAPI::test_create_review_rating_out_of_range` |
| **BUG-03** | `Reviews API` | `POST /movies/{id}/reviews` отклоняет пустой текст отзыва (`""`) кодом `400 Bad Request` | Сохраняет отзыв с пустым текстом (`201 Created`) | `TestReviewsAPI::test_create_review_empty_text` |
| **BUG-04** | `Genres API` | `POST /genres` с `{"name": ""}` возвращает ошибку валидации `400 Bad Request` | Пустое имя не валидируется; возвращает `409 Conflict` из-за ранее созданной пустой записи в БД | `TestGenresAPI::test_create_genre_empty_name` |
| **BUG-05** | `Payment API` | `GET /user` возвращает `200 OK` для всех авторизованных ролей (`USER`, `ADMIN`, `SUPER_ADMIN`) | Для `USER` и `SUPER_ADMIN` — `200 OK`, но для роли `ADMIN` возвращает `403 Forbidden` | `TestPaymentAPI::test_get_user_payments_success[admin]` |
| **BUG-06** | `User API` | `GET /user` с невалидными query-параметрами `roles` или `createdAt` возвращает `400 Bad Request` | Необработанная ошибка сервера `500 Internal Server Error` | `TestUserAPI::test_get_users_invalid_params` |
| **BUG-07** | `Payment UI / API` | Оплата тестовой картой проходит с актуальным годом из выпадающего списка UI (`2026..2035`) | В 2026+ UI не даёт выбрать `2025`, а mock-сервис оплаты отклоняет любой срок кроме захардкоженного `12/25` (`400`) | `TestPaymentAndProfileUI::test_ui_buy_ticket_with_current_calendar_year_dropdown` |

---

## Лицензия

Проект распространяется под лицензией [MIT](LICENSE).
