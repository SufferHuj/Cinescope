import logging
from collections.abc import Generator
from typing import Any

import pytest
import requests

from api.api_manager import ApiManager
from api_models.auth_model import RegisterUserRequest
from constants import Roles
from entities.user import User
from resources.user_creds import SuperAdminCreds
from utils.data_generator import DataGenerator

logger = logging.getLogger(__name__)


@pytest.fixture(scope="function")
def test_user() -> RegisterUserRequest:
    """Генерация случайных валидных данных пользователя для тестов."""
    random_password = DataGenerator.generation_random_password()

    return RegisterUserRequest(
        email=DataGenerator.generation_random_email(),
        fullName=DataGenerator.generation_random_name(),
        password=random_password,
        passwordRepeat=random_password,
        roles=[Roles.USER],
    )


@pytest.fixture(scope="session")
def super_admin() -> Generator[User, None, None]:
    """Авторизованный пользователь SUPER_ADMIN на время всей тестовой сессии."""
    user_name = SuperAdminCreds.USERNAME
    password = SuperAdminCreds.PASSWORD

    if not user_name or not password:
        raise ValueError(
            "SUPER_ADMIN_USERNAME и SUPER_ADMIN_PASSWORD должны быть установлены в переменных окружения"
        )

    http_session = requests.Session()
    manager = ApiManager(http_session)
    admin_user = User(
        email=user_name,
        password=password,
        roles=[Roles.SUPER_ADMIN.value],
        api_manager=manager,
    )
    admin_user.api.auth_api.authenticate(admin_user.creds)

    yield admin_user

    manager.close_session()


@pytest.fixture(scope="function")
def registered_user(
    api_manager: ApiManager,
    super_admin: User,
    test_user: RegisterUserRequest,
) -> Generator[dict[str, Any], None, None]:
    """Регистрирует нового пользователя и удаляет его в teardown без мутации api_manager."""
    response = api_manager.auth_api.register_user(user_data=test_user, expected_status=201)
    response_data = response.json()

    created_user = test_user.model_dump()
    created_user["id"] = response_data["id"]
    created_user["password_plain"] = test_user.password

    yield created_user

    try:
        super_admin.api.user_api.clean_up_user(user_id=created_user["id"])
    except Exception as exc:
        logger.warning(f"Failed to clean up registered user {created_user.get('id')}: {exc}")


@pytest.fixture(scope="function")
def creation_user_data(test_user: RegisterUserRequest) -> dict[str, Any]:
    """Payload для создания верифицированного пользователя через User API."""
    updated_data = test_user.model_dump()
    updated_data.update({"verified": True, "banned": False})
    return updated_data


@pytest.fixture(scope="function")
def common_user(
    user_session,
    super_admin: User,
    creation_user_data: dict[str, Any],
) -> Generator[User, None, None]:
    """Создаёт авторизованного пользователя с ролью USER и удаляет его после теста."""
    new_session = user_session()
    response = super_admin.api.user_api.create_user(creation_user_data)
    user_id = response.json()["id"]

    user = User(
        email=creation_user_data["email"],
        password=creation_user_data["password"],
        roles=[Roles.USER.value],
        api_manager=new_session,
        user_id=user_id,
    )
    user.api.auth_api.authenticate(user.creds)

    yield user

    try:
        super_admin.api.user_api.clean_up_user(user_id=user_id)
    except Exception as exc:
        logger.warning(f"Failed to clean up common_user {user_id}: {exc}")


@pytest.fixture(scope="function")
def admin(
    user_session,
    super_admin: User,
    creation_user_data: dict[str, Any],
) -> Generator[User, None, None]:
    """Создаёт авторизованного пользователя с ролью ADMIN и удаляет его после теста."""
    new_session = user_session()
    response = super_admin.api.user_api.create_user(creation_user_data)
    user_id = response.json()["id"]

    super_admin.api.user_api.patch_user(user_id, {"roles": [Roles.ADMIN.value]})

    admin_user = User(
        email=creation_user_data["email"],
        password=creation_user_data["password"],
        roles=[Roles.ADMIN.value],
        api_manager=new_session,
        user_id=user_id,
    )
    admin_user.api.auth_api.authenticate(admin_user.creds)

    yield admin_user

    try:
        super_admin.api.user_api.clean_up_user(user_id=user_id)
    except Exception as exc:
        logger.warning(f"Failed to clean up admin {user_id}: {exc}")


@pytest.fixture(scope="function")
def general_user(request: pytest.FixtureRequest) -> User:
    """Фикстура для параметризации тестов по ролям пользователей (indirect)."""
    return request.getfixturevalue(request.param)
