from api.api_manager import ApiManager


class User:
    """Бизнес-сущность пользователя в тестах, инкапсулирующая креды и API-клиент."""

    def __init__(
        self,
        email: str,
        password: str,
        roles: list[str],
        api_manager: ApiManager,
        user_id: str | None = None,
    ) -> None:
        self.email = email
        self.password = password
        self.roles = roles
        self.api = api_manager
        self.id = user_id

    @property
    def creds(self) -> tuple[str, str]:
        """Возвращает учётные данные пользователя в виде кортежа (email, password)."""
        return self.email, self.password
