from enum import Enum

from config import settings


class PaymentStatus(str, Enum):
    """Перечисление статусов платежа. Соответствует типу public.\"Status\" в базе данных."""

    SUCCESS = "SUCCESS"
    INVALID_CARD = "INVALID_CARD"
    ERROR = "ERROR"


class Roles(str, Enum):
    """Перечисление ролей пользователей в системе."""

    USER = "USER"
    ADMIN = "ADMIN"
    SUPER_ADMIN = "SUPER_ADMIN"


# URL-адреса сервисов (берутся из централизованной конфигурации)
BASE_URL = settings.auth_base_url
MOVIES_API_BASE_URL = settings.movies_base_url
PAYMENT_API_BASE_URL = settings.payment_base_url
UI_BASE_URL = settings.ui_base_url
DEMOQA_BASE_URL = settings.demoqa_base_url

# Стандартные HTTP заголовки для API запросов
HEADERS = {
    "Content-Type": "application/json",
    "Accept": "application/json",
}

# Эндпоинты для аутентификации
LOGIN_ENDPOINT = "/login"
REGISTER_ENDPOINT = "/register"

# Константы для цветов в логах
RED = "\033[31m"
GREEN = "\033[32m"
PURPLE = "\033[35m"
RESET = "\033[0m"
