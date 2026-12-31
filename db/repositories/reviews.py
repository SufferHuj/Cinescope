from typing import Any

from sqlalchemy import select

from db.models.review import ReviewDBModel

from .base import Repository


class ReviewRepository(Repository):
    def create(self, review_data: dict[str, Any]) -> ReviewDBModel:
        review = ReviewDBModel(**review_data)
        self._add(review)
        return review

    def get(self, movie_id: int, user_id: str) -> ReviewDBModel | None:
        stmt = select(ReviewDBModel).where(
            ReviewDBModel.movie_id == movie_id,
            ReviewDBModel.user_id == user_id,
        )
        return self.session.scalar(stmt)

    def by_movie(self, movie_id: int) -> list[ReviewDBModel]:
        stmt = select(ReviewDBModel).where(ReviewDBModel.movie_id == movie_id)
        return list(self.session.scalars(stmt))

    def exists(self, movie_id: int, user_id: str) -> bool:
        return self.get(movie_id, user_id) is not None

    def update_rating(self, movie_id: int, user_id: str, new_rating: int) -> bool:
        review = self.get(movie_id, user_id)
        if review:
            review.rating = new_rating
            self.session.flush()
            return True
        return False

    def update_text(self, movie_id: int, user_id: str, new_text: str) -> bool:
        review = self.get(movie_id, user_id)
        if review:
            review.text = new_text
            self.session.flush()
            return True
        return False

    def set_hidden(self, movie_id: int, user_id: str, *, hidden: bool) -> bool:
        review = self.get(movie_id, user_id)
        if review is None:
            return False
        review.hidden = hidden
        self.session.flush()
        return True

    def delete_by_ids(self, movie_id: int, user_id: str) -> bool:
        review = self.get(movie_id, user_id)
        if review:
            self.delete(review)
            return True
        return False
