"""Единый базовый класс для всех SQLAlchemy 2.0 ORM-моделей проекта."""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Декларативная база ORM-моделей Cinescope."""
