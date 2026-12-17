from config import settings


class MoviesDbCreds:
    """Учётные данные для подключения к активной БД PostgreSQL (stage или local)."""

    HOST = settings.active_db_host
    PORT = settings.active_db_port
    DATABASE_NAME = settings.active_db_name
    USERNAME = settings.active_db_username
    PASSWORD = settings.active_db_password
