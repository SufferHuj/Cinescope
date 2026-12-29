import random
import string
import uuid
from datetime import datetime

from faker import Faker

faker = Faker()


def generate_email() -> str:
    random_string = "".join(random.choices(string.ascii_lowercase + string.digits, k=8))
    return f"kek{random_string}@gmail.com"


def generate_name() -> str:
    return f"{faker.first_name()} {faker.last_name()}"


def generate_password() -> str:
    """Генерация пароля, соответствующего политике сложности (верхний/нижний регистр, цифра, >= 8 символов)."""
    upper = random.choice(string.ascii_uppercase)
    lower = random.choice(string.ascii_lowercase)
    digit = random.choice(string.digits)

    special_chars = "?@#$%^&*|:"
    all_chars = string.ascii_letters + string.digits + special_chars

    remaining_length = random.randint(6, 16)
    remaining_chars = "".join(random.choices(all_chars, k=remaining_length))

    password = list(upper + lower + digit + remaining_chars)
    random.shuffle(password)

    return "".join(password)


def generate_uuid() -> str:
    return str(uuid.uuid4())


def generate_user_data() -> dict:
    """Генерирует полный набор данных для создания тестового пользователя через БД"""

    return {
        "id": generate_uuid(),
        "email": generate_email(),
        "full_name": generate_name(),
        "password": generate_password(),
        "created_at": datetime.now(),
        "updated_at": datetime.now(),
        "verified": False,
        "banned": False,
        "roles": "{USER}",
    }
