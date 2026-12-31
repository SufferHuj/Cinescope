from sqlalchemy.orm import Session

from db.repositories.accounts import AccountRepository
from db.repositories.genres import GenreRepository
from db.repositories.movies import MovieRepository
from db.repositories.payments import PaymentRepository
from db.repositories.reviews import ReviewRepository
from db.repositories.users import UserRepository


class DBManager:
    """Все репозитории используют одну сессию в рамках теста."""

    def __init__(self, session: Session) -> None:
        self.session = session
        self.accounts = AccountRepository(session)
        self.genres = GenreRepository(session)
        self.movies = MovieRepository(session)
        self.payments = PaymentRepository(session)
        self.reviews = ReviewRepository(session)
        self.users = UserRepository(session)
