import allure

from utils.generators import faker, generate_user_data


@allure.epic("Cinescope Database")
@allure.feature("Reviews Table")
class TestDBReviews:
    def test_review_crud_operations(self, db, created_test_user, movie_test_data, review_test_data):
        """Поиск отзыва по паре фильм и пользователь."""
        created_movie = db.movies.create(movie_test_data)

        review_data = review_test_data.copy()
        review_data.update({"movie_id": created_movie.id, "user_id": created_test_user.id})

        created_review = db.reviews.create(review_data)

        retrieved_review = db.reviews.get(created_review.movie_id, created_review.user_id)
        assert retrieved_review is not None
        assert retrieved_review.text == review_data["text"]
        assert retrieved_review.rating == review_data["rating"]

        assert db.reviews.exists(created_review.movie_id, created_review.user_id)

        fake_user_data = generate_user_data()
        fake_movie_id = faker.random_int(min=99999, max=999999)
        non_existent_review = db.reviews.get(fake_movie_id, fake_user_data["id"])
        assert non_existent_review is None

        assert not db.reviews.exists(fake_movie_id, fake_user_data["id"])

    def test_review_filtering_by_movie(self, db, movie_test_data, review_test_data):
        """Выборка отзывов одного фильма."""
        created_movie = db.movies.create(movie_test_data)

        for _ in range(2):
            user_data = generate_user_data()
            test_user = db.users.create(user_data)

            review_data = review_test_data.copy()
            review_data.update({"movie_id": created_movie.id, "user_id": test_user.id})
            db.reviews.create(review_data)

        movie_reviews = db.reviews.by_movie(created_movie.id)

        assert len(movie_reviews) >= 2

        for review in movie_reviews:
            assert review.movie_id == created_movie.id

    def test_review_update_operations(self, db, created_test_user, movie_test_data, review_test_data):
        """Изменение оценки, текста и видимости отзыва."""
        created_movie = db.movies.create(movie_test_data)

        review_data = review_test_data.copy()
        review_data.update(
            {
                "movie_id": created_movie.id,
                "user_id": created_test_user.id,
                "rating": 3,  # Фиксированный рейтинг для теста обновления
            }
        )

        created_review = db.reviews.create(review_data)

        new_rating = 5
        db.reviews.update_rating(created_review.movie_id, created_review.user_id, new_rating)

        updated_review = db.reviews.get(created_review.movie_id, created_review.user_id)
        assert updated_review.rating == new_rating

        new_text = "Обновленный текст отзыва"
        db.reviews.update_text(created_review.movie_id, created_review.user_id, new_text)

        updated_review = db.reviews.get(created_review.movie_id, created_review.user_id)
        assert updated_review.text == new_text

        db.reviews.set_hidden(created_review.movie_id, created_review.user_id, hidden=True)

        hidden_review = db.reviews.get(created_review.movie_id, created_review.user_id)
        assert hidden_review.hidden is True

        db.reviews.set_hidden(created_review.movie_id, created_review.user_id, hidden=False)

        shown_review = db.reviews.get(created_review.movie_id, created_review.user_id)
        assert shown_review.hidden is False

    def test_review_deletion(self, db, created_test_user, movie_test_data, review_test_data):
        """Удаление отзыва по объекту и составному ключу."""
        created_movie = db.movies.create(movie_test_data)

        review_data = review_test_data.copy()
        review_data.update({"movie_id": created_movie.id, "user_id": created_test_user.id})

        created_review = db.reviews.create(review_data)

        db.reviews.delete(created_review)

        assert not db.reviews.exists(created_review.movie_id, created_review.user_id)

        new_review = db.reviews.create(review_data)

        db.reviews.delete_by_ids(new_review.movie_id, new_review.user_id)

        assert not db.reviews.exists(new_review.movie_id, new_review.user_id)
