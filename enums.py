from enum import Enum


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
