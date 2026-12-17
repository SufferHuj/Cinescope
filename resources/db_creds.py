from config import settings


class MoviesDbCreds:
    """Учётные данные для подключения к БД PostgreSQL."""

    HOST = settings.db_movies_host
    PORT = settings.db_movies_port
    DATABASE_NAME = settings.db_movies_name
    USERNAME = settings.db_movies_username
    PASSWORD = settings.db_movies_password
