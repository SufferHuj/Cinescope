from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from db_models.db_review_model import ReviewDBModel

from .base_db_helper import BaseDBHelper


class ReviewDBHelper(BaseDBHelper):
    """Хелпер для работы с отзывами в базе данных."""

    def __init__(self, db_session: Session) -> None:
        super().__init__(db_session)

    def create_test_review(self, review_data: dict[str, Any]) -> ReviewDBModel:
        """Создаёт тестовый отзыв в базе данных."""
        review = ReviewDBModel(**review_data)
        self.db_session.add(review)
        self.db_session.commit()
        self.db_session.refresh(review)
        return review

    def get_review_by_ids(self, movie_id: int, user_id: str) -> ReviewDBModel | None:
        """Получает отзыв по составному ключу (movie_id, user_id)."""
        stmt = select(ReviewDBModel).where(
            ReviewDBModel.movie_id == movie_id,
            ReviewDBModel.user_id == user_id,
        )
        return self.db_session.scalars(stmt).first()

    def get_reviews_by_movie_id(self, movie_id: int) -> list[ReviewDBModel]:
        """Получает все отзывы для определённого фильма."""
        stmt = select(ReviewDBModel).where(ReviewDBModel.movie_id == movie_id)
        return list(self.db_session.scalars(stmt).all())

    def review_exists_by_ids(self, movie_id: int, user_id: str) -> bool:
        """Проверяет существование отзыва по ID фильма и ID пользователя."""
        return self.get_review_by_ids(movie_id, user_id) is not None

    def update_review_rating(self, movie_id: int, user_id: str, new_rating: int) -> bool:
        """Обновляет рейтинг отзыва."""
        review = self.get_review_by_ids(movie_id, user_id)
        if review:
            review.rating = new_rating
            self.db_session.commit()
            return True
        return False

    def update_review_text(self, movie_id: int, user_id: str, new_text: str) -> bool:
        """Обновляет текст отзыва."""
        review = self.get_review_by_ids(movie_id, user_id)
        if review:
            review.text = new_text
            self.db_session.commit()
            return True
        return False

    def hide_review(self, movie_id: int, user_id: str) -> bool:
        """Скрывает отзыв."""
        review = self.get_review_by_ids(movie_id, user_id)
        if review:
            review.hidden = True
            self.db_session.commit()
            return True
        return False

    def show_review(self, movie_id: int, user_id: str) -> bool:
        """Показывает скрытый отзыв."""
        review = self.get_review_by_ids(movie_id, user_id)
        if review:
            review.hidden = False
            self.db_session.commit()
            return True
        return False

    def delete_review(self, review: ReviewDBModel) -> None:
        """Удаляет отзыв из базы данных."""
        self.db_session.delete(review)
        self.db_session.commit()

    def delete_review_by_ids(self, movie_id: int, user_id: str) -> bool:
        """Удаляет отзыв по составному ключу."""
        review = self.get_review_by_ids(movie_id, user_id)
        if review:
            self.db_session.delete(review)
            self.db_session.commit()
            return True
        return False
