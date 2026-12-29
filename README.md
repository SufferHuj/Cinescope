# Cinescope Tests

[![CI](https://github.com/SufferHuj/Cinescope/actions/workflows/ci.yml/badge.svg)](https://github.com/SufferHuj/Cinescope/actions/workflows/ci.yml)
[![Allure Report](https://img.shields.io/badge/Allure_Report-GitHub_Pages-FF6C37)](https://sufferhuj.github.io/Cinescope/)

Автотесты для онлайн-кинотеатра **Cinescope**: три REST-сервиса (`Auth`, `Movies / Genres / Reviews`, `Payments`), база PostgreSQL и веб-интерфейс на React/Next.js.

**Стек:** Python 3.10+, Pytest (`xdist`, `mock`), Playwright, Pydantic v2 (`pydantic-settings`), SQLAlchemy 2.x, PostgreSQL 16, Allure, Docker, Ruff, mypy, pre-commit, GitHub Actions.

## Как устроен проект

Тесты разбиты на четыре слоя:

- `tests/unit/` (18 тестов) — проверки самого фреймворка без сети и БД: маскировка секретов, `HTTPClient` на моках, валидаторы Pydantic, генераторы данных, сдвиг `--seed` под `xdist` и парсер CI-сводки.
- `tests/db/` (25 тестов) — прямые проверки таблиц, ограничений (`UNIQUE`, `FK ON DELETE CASCADE`) и транзакций через репозитории на SQLAlchemy 2.x. Работают и на `stage`, и локально в Docker PostgreSQL 16.
- `tests/api/` (83 теста) — позитивные, негативные и ролевые (`GUEST`, `USER`, `ADMIN`, `SUPER_ADMIN`) проверки API с валидацией ответов через Pydantic v2.
- `tests/e2e/` и `tests/ui/` (4 + 15 тестов) — проверки консистентности `API <-> PostgreSQL` и UI-сценарии на Playwright (Page Object поверх `data-qa-id`).

В `tests/demoqa/` отдельно лежат учебные UI-тесты под demoqa.com. В обычных запусках они отключены через `addopts` и гоняются только явно (`pytest -m demoqa`).

### Технические детали

- Профили окружений переключаются через `ENV=local|stage` ([config.py](config.py)). На каждый push в CI запускаются `ruff`, `mypy`, `unit` и `db` против локального PostgreSQL со схемой стенда ([docker/init_db.sql](docker/init_db.sql)), поэтому базовый прогон не зависит от доступности внешнего стенда. Если `stage` недоступен, session health-check переводит stage-тесты в `SKIPPED` с понятной причиной.
- `super_admin` логинится один раз на сессию; в `AuthAPI.authenticate` добавлен retry с небольшим jitter, иначе при одновременном входе 4 воркеров `pytest-xdist` бэкенд периодически отдаёт `500` на записи токена. С `-n 4` прогон API сократился с ~2.5 минут до ~40 секунд. Для данных, созданных через API, предусмотрена отдельная очистка.
- [HTTPClient](api/client.py) маскирует известные поля JSON и заголовки при записи HTTP-логов и вложений Allure. Эта маскировка не распространяется на артефакты браузера. Скриншоты и `trace.zip` Playwright сохраняются только при падении теста.
- Фронтенд Cinescope хранит `accessToken` только в замыкании JS, а при прямом `page.goto()` его запрос `GET /refresh-tokens` возвращает `401` и сбрасывает сессию. Фикстура `authenticated_page` перехватывает этот запрос и отдаёт реальный payload логина из API — тесты сразу открывают `/movies/{id}`, `/payment` и `/profile` авторизованными. Для проверки поведения UI при `500` от платёжного сервиса и подмены ответов API используется `page.route`.
- При запуске в шапке pytest выводится `seed` для `random` и `Faker` (со сдвигом по номеру воркера `xdist`), чтобы при необходимости воспроизвести прогон через `--seed=<N>`.

## Структура

```text
Cinescope/
├── .github/workflows/ci.yml   # CI: ruff/mypy/unit, local DB, Stage API/E2E/UI, cron раз в 3 дня, Allure Pages
├── api/                       # HTTPClient, клиенты сервисов и ApiManager
├── api_models/                # Pydantic v2 модели запросов и ответов
├── db/
│   ├── client.py              # Подключение к PostgreSQL
│   ├── manager.py             # DBManager с общей сессией на тест
│   ├── models/                # ORM-модели SQLAlchemy
│   └── repositories/          # Запросы к БД по предметным областям
├── docker/init_db.sql         # Схема БД Cinescope (8 таблиц, Enum, FK) и базовые жанры
├── entities/                  # User с учётными данными и отдельной HTTP-сессией
├── fixtures/                  # Фикстуры pytest (auth, db, ui, тестовые сущности)
├── resources/                 # Тестовая карта платёжного шлюза
├── tests/                     # unit / api / db / e2e / ui / demoqa
├── ui_models/                 # Page Objects: Base, Login, Register, Movies, Payment, Profile
├── utils/                     # Генераторы данных, пути артефактов, генератор CI-сводки
├── enums.py                   # Роли пользователей и статусы платежей
├── config.py                  # Конфиг окружений (pydantic-settings)
├── conftest.py                # Подключение фикстур, --seed, авто-маркировка по папкам
├── docker-compose.yml         # Локальный PostgreSQL 16
├── Dockerfile                 # Образ на базе mcr.microsoft.com/playwright/python
├── .pre-commit-config.yaml    # Хуки ruff, mypy, проверка YAML/TOML и запрет коммита .env
├── requirements.txt           # Сгенерированные версии для pip, Docker и CI
└── pyproject.toml             # Зависимости и настройки pytest / ruff / mypy
```

## Запуск

### Установка

```bash
git clone https://github.com/SufferHuj/Cinescope.git
cd Cinescope

python -m venv .venv
# PowerShell: .\.venv\Scripts\Activate.ps1
# Bash/Zsh:   source .venv/bin/activate

pip install -r requirements.txt
python -m playwright install chromium
```

Зависимости меняем в [pyproject.toml](pyproject.toml). Для обновления [requirements.txt](requirements.txt) нужен [uv](https://docs.astral.sh/uv/). В обычном запуске достаточно pip.

```bash
uv pip compile pyproject.toml --extra dev --universal --python-version 3.10 --no-annotate --output-file requirements.txt
```

### Работа с БД

Фикстура `db` создаёт одну сессию на тест. Через неё доступны репозитории, например `db.movies.get_by_id(movie_id)` и `db.users.count()`. Репозитории вызывают `flush()` для отправки изменений в PostgreSQL. Внешняя транзакция откатывается после теста, в том числе при ошибке. Записи из других соединений, например через API, требуют отдельной очистки.

### Локально без стенда (Docker)

```bash
docker compose up -d db

# Bash/Zsh:
ENV=local STAGE_HEALTHCHECK=false pytest -m "unit or db" -n auto -v

# PowerShell:
$env:ENV="local"; $env:STAGE_HEALTHCHECK="false"; pytest -m "unit or db" -n auto -v
```

### Против stage-стенда

Скопируйте [`.env.example`](.env.example) в `.env` и заполните `SUPER_ADMIN_*` и `DB_MOVIES_*`:

```bash
pytest -v                                     # все 145 тестов Cinescope (без demoqa)
pytest -m smoke -v                            # быстрый smoke по всем слоям
pytest -m "(api or e2e) and not ui" -n 4 -v   # API + API<->DB в 4 потока (~40 сек)
pytest -m ui -v                               # Playwright UI (headless; с окном — --headed)
pytest -m api --seed=482910                   # повтор прогона с тем же seed
pytest -m demoqa -v                           # учебный набор demoqa.com
```

### Отчёты и проверки кода

Отчёт последнего полного прогона публикуется на [GitHub Pages](https://sufferhuj.github.io/Cinescope/) (обычные push-прогоны его не перезаписывают; история трендов обновляется при ручном `workflow_dispatch` и по ночному крону раз в 3 дня).

```bash
pytest -m "unit or api or e2e or ui" --alluredir=allure-results
allure serve allure-results

ruff check .
ruff format --check .
mypy .

pre-commit install
pre-commit run --all-files
```

## Покрытие

| Слой / сервис | Основные сценарии | Роли / условия | Тестов |
| --- | --- | --- | :---: |
| **Auth API** | `POST /register`, `POST /login`; валидация пароля и дубликатов email (`400`, `401`, `409`) | `GUEST`, `USER` | 8 |
| **User API** | CRUD `/user`, фильтры, пагинация, права доступа (`403`), негатив (`400`, `404`) | `USER`, `ADMIN`, `SUPER_ADMIN` | 11 |
| **Movies API** | CRUD `/movies`, фильтры по цене/локации/жанру, RBAC (`403`, `404`) | `USER`, `ADMIN`, `SUPER_ADMIN` | 14 |
| **Genres API** | `GET / POST / DELETE /genres`, RBAC (`401`, `403`, `404`, `400`) | `GUEST`..`SUPER_ADMIN` | 13 |
| **Reviews API** | Создание, правка, скрытие/показ (`hide`/`show`), границы рейтинга, дубликаты (`409`) | `GUEST`, `USER`, `SUPER_ADMIN` | 15 |
| **Payment API** | `POST /create`, `/user`, `/user/{id}`, `/find-all`, невалидная карта и пагинация | `GUEST`..`SUPER_ADMIN` | 22 |
| **PostgreSQL DB** | CRUD по таблицам, `UNIQUE`, каскадные удаления, транзакции счетов и rollback | `local` Docker / `stage` | 25 |
| **E2E (API + DB)** | Регистрация (хеш пароля в БД), жизненный цикл фильма, модерация отзыва, запись платежа | `API` + `PostgreSQL` | 4 |
| **Cinescope UI** | Регистрация/логин, фильтры каталога (Radix Select), цикл отзыва UI+API, покупка билета + профиль, `page.route` (`500`, моки) | Headless Chromium (`authenticated_page`) | 15 |
| **Framework Unit** | Маскировка секретов, `HTTPClient`, `AuthAPI`, Pydantic-валидаторы, health-check, `--seed`, `ci_summary` | Offline (`pytest-mock`) | 18 |

## Известные баги стенда

Баги, которые воспроизводятся на учебном стенде, помечены `@pytest.mark.xfail(strict=True)`. Если на бэкенде что-то починят, тест упадёт с `XPASS` — в CI сразу будет видно, что маркер пора снимать.

| ID | Где | Ожидается | Факт на стенде | Тест |
| --- | --- | --- | --- | --- |
| **BUG-01** | `User API` | `GET /user/{uuid}` для несуществующего пользователя → `404` | Возвращает `200 OK` с `{}` | `TestUserAPI::test_get_user_not_found` |
| **BUG-02** | `Reviews API` | `POST /movies/{id}/reviews` с рейтингом вне `1..5` → `400` | Принимает `rating: 0` и `rating: 7` (`201`) | `TestReviewsAPI::test_create_review_rating_out_of_range` |
| **BUG-03** | `Reviews API` | `POST /movies/{id}/reviews` с пустым `text: ""` → `400` | Создаёт отзыв с пустым текстом (`201`) | `TestReviewsAPI::test_create_review_empty_text` |
| **BUG-04** | `Genres API` | `POST /genres` с `{"name": ""}` → `400` | Нет валидации пустого имени; возвращает `409` из-за уже существующей пустой записи в БД | `TestGenresAPI::test_create_genre_empty_name` |
| **BUG-05** | `Payment API` | `GET /user` возвращает `200` для всех авторизованных ролей | Для `USER` и `SUPER_ADMIN` — `200`, для `ADMIN` — `403` | `TestPaymentAPI::test_get_user_payments_success[admin]` |
| **BUG-06** | `User API` | `GET /user` с невалидными `roles` / `createdAt` → `400` | Падает с `500 Internal Server Error` | `TestUserAPI::test_get_users_invalid_params` |
| **BUG-07** | `Payment UI / API` | Оплата тестовой картой проходит с годом из выпадающего списка UI (`2026..2035`) | В 2026+ UI не даёт выбрать `2025`, а mock-шлюз отклоняет любой срок кроме захардкоженного `12/25` (`400`) | `TestPaymentAndProfileUI::test_ui_buy_ticket_with_current_calendar_year_dropdown` |

Лицензия: [MIT](LICENSE).
