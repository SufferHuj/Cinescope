import pytest

from api.api_manager import ApiManager
from api_models.auth_model import ErrorResponse
from api_models.review_model import (
    CreateReviewResponse,
    GetReviewResponse,
    HideShowReviewResponse,
    UpdateReviewResponse,
)
from utils.data_generator import faker as global_faker


class TestReviewsAPI:
    """Класс тестов для API отзывов."""

    # GET /movies/{movieId}/reviews
    def test_get_movie_reviews_success(self, api_manager: ApiManager, common_user, create_movie, review_data):
        """Успешное получение отзывов фильма (PUBLIC доступ) после создания отзыва."""
        movie_id = create_movie
        common_user.api.reviews_api.create_review(
            movie_id=movie_id,
            review_data=review_data,
            expected_status=201,
        )

        response = api_manager.reviews_api.get_movie_reviews(
            movie_id=movie_id,
            expected_status=200,
        )
        response_data = response.json()

        assert isinstance(response_data, list), "Ответ должен содержать список отзывов"
        assert len(response_data) == 1, "Ожидался 1 созданный отзыв"

        review = GetReviewResponse(**response_data[0])
        assert review.userId == common_user.id
        assert review.text == review_data["text"]
        assert review.rating == review_data["rating"]

    # POST /movies/{movieId}/reviews
    def test_create_review_success(self, common_user, create_movie, review_data):
        """Успешное создание отзыва авторизованным пользователем."""
        response = common_user.api.reviews_api.create_review(
            movie_id=create_movie,
            review_data=review_data,
            expected_status=201,
        )
        created_review = CreateReviewResponse(**response.json())

        assert created_review.userId == common_user.id, "ID пользователя в отзыве не совпадает"
        assert created_review.text == review_data["text"], "Текст отзыва должен совпадать"
        assert created_review.rating == review_data["rating"], "Рейтинг должен совпадать"

    # PUT /movies/{movieId}/reviews
    def test_update_review_success(self, common_user, create_movie, review_data):
        """Успешное редактирование отзыва."""
        create_response = common_user.api.reviews_api.create_review(
            movie_id=create_movie,
            review_data=review_data,
            expected_status=201,
        )
        CreateReviewResponse(**create_response.json())

        updated_review_data = {
            "rating": global_faker.random_int(min=1, max=5),
            "text": f"Обновленный тестовый отзыв - {global_faker.text(max_nb_chars=50)}",
        }

        response = common_user.api.reviews_api.update_review(
            movie_id=create_movie,
            review_data=updated_review_data,
            expected_status=200,
        )
        updated_review = UpdateReviewResponse(**response.json())

        assert updated_review.text == updated_review_data["text"], "Текст отзыва должен быть обновлен"
        assert updated_review.rating == updated_review_data["rating"], "Рейтинг должен быть обновлен"

    # PATCH /movies/{movieId}/reviews/hide/{userId}
    def test_hide_review_success(self, super_admin, common_user, create_movie, review_data):
        """Успешное скрытие отзыва администратором."""
        create_response = common_user.api.reviews_api.create_review(
            movie_id=create_movie,
            review_data=review_data,
            expected_status=201,
        )
        created_review = CreateReviewResponse(**create_response.json())

        response = super_admin.api.reviews_api.hide_review(
            movie_id=create_movie,
            user_id=created_review.userId,
            expected_status=200,
        )
        hide_response = HideShowReviewResponse(**response.json())

        assert hide_response.userId == created_review.userId
        assert hide_response.text == review_data["text"]

    # PATCH /movies/{movieId}/reviews/show/{userId}
    def test_show_review_success(self, super_admin, common_user, create_movie, review_data):
        """Успешный показ скрытого отзыва администратором."""
        create_response = common_user.api.reviews_api.create_review(
            movie_id=create_movie,
            review_data=review_data,
            expected_status=201,
        )
        created_review = CreateReviewResponse(**create_response.json())

        super_admin.api.reviews_api.hide_review(
            movie_id=create_movie,
            user_id=created_review.userId,
            expected_status=200,
        )
        response = super_admin.api.reviews_api.show_review(
            movie_id=create_movie,
            user_id=created_review.userId,
            expected_status=200,
        )
        show_response = HideShowReviewResponse(**response.json())

        assert show_response.userId == created_review.userId
        assert show_response.text == review_data["text"]

    # НЕГАТИВНЫЕ ТЕСТЫ
    @pytest.mark.negative
    def test_get_movie_reviews_not_found(self, api_manager: ApiManager):
        """Получение отзывов для несуществующего фильма."""
        nonexistent_movie_id = global_faker.random_number(digits=6, fix_len=True)
        api_manager.reviews_api.get_movie_reviews(
            movie_id=nonexistent_movie_id,
            expected_status=404,
        )

    @pytest.mark.negative
    def test_create_review_unauthorized(self, api_manager: ApiManager, create_movie, review_data):
        """Создание отзыва неавторизованным пользователем."""
        api_manager.reviews_api.create_review(
            movie_id=create_movie,
            review_data=review_data,
            expected_status=401,
        )

    @pytest.mark.negative
    def test_create_review_movie_not_found(self, common_user, review_data):
        """Создание отзыва для несуществующего фильма."""
        fake_movie_id = global_faker.random_number(digits=6, fix_len=True)
        common_user.api.reviews_api.create_review(
            movie_id=fake_movie_id,
            review_data=review_data,
            expected_status=404,
        )

    @pytest.mark.negative
    def test_create_review_bad_request(self, common_user, create_movie):
        """Создание отзыва с некорректным типом рейтинга (ожидается 400 Bad Request)."""
        invalid_review_data = {
            "text": "Некорректный отзыв",
            "rating": "invalid_rating",
        }

        response = common_user.api.reviews_api.create_review(
            movie_id=create_movie,
            review_data=invalid_review_data,
            expected_status=400,
        )
        error_data = ErrorResponse(**response.json())
        assert error_data.statusCode == 400
        assert error_data.error == "Bad Request"

    @pytest.mark.negative
    def test_create_review_conflict(self, common_user, create_movie, review_data):
        """Попытка создания дублирующего отзыва тем же пользователем (409 Conflict)."""
        common_user.api.reviews_api.create_review(
            movie_id=create_movie,
            review_data=review_data,
            expected_status=201,
        )
        common_user.api.reviews_api.create_review(
            movie_id=create_movie,
            review_data=review_data,
            expected_status=409,
        )

    @pytest.mark.negative
    def test_update_review_unauthorized(self, api_manager: ApiManager, create_movie, review_data):
        """Редактирование отзыва неавторизованным пользователем."""
        api_manager.reviews_api.update_review(
            movie_id=create_movie,
            review_data=review_data,
            expected_status=401,
        )

    @pytest.mark.negative
    def test_update_review_not_found(self, common_user, review_data):
        """Редактирование отзыва для несуществующего фильма."""
        nonexistent_movie_id = global_faker.random_number(digits=6, fix_len=True)
        common_user.api.reviews_api.update_review(
            movie_id=nonexistent_movie_id,
            review_data=review_data,
            expected_status=404,
        )
