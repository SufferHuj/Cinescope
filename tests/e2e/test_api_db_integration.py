"""Сквозные интеграционные тесты API ↔ PostgreSQL."""

import allure
import pytest

from api.api_manager import ApiManager
from api_models.auth_model import RegisterUserResponse
from api_models.movie_model import CreateMovieResponse
from constants import PaymentStatus
from db_requester.db_helpers import DBHelper
from entities.user import User


@allure.epic("Cinescope E2E")
@allure.feature("API <-> PostgreSQL Consistency")
@pytest.mark.e2e
class TestApiDbIntegration:
    """Проверка консистентности состояния PostgreSQL после операций через REST API."""

    @pytest.mark.smoke
    def test_register_user_persists_hashed_password_in_db(
        self,
        api_manager: ApiManager,
        super_admin: User,
        db_helper: DBHelper,
        test_user,
    ):
        """Регистрация через POST /register создаёт запись в БД с хешированным паролем."""
        response = api_manager.auth_api.register_user(test_user, expected_status=201)
        registered = RegisterUserResponse(**response.json())

        try:
            db_user = db_helper.users.get_user_by_id(registered.id)
            assert db_user is not None, "Пользователь не найден в таблице users после регистрации"
            assert db_user.email == test_user.email
            assert db_user.full_name == test_user.fullName
            assert db_user.password != test_user.password, "Пароль не должен храниться в БД в открытом виде"
        finally:
            super_admin.api.user_api.clean_up_user(registered.id)

        db_helper.db_session.expire_all()
        assert db_helper.users.get_user_by_id(registered.id) is None, "Пользователь должен быть удалён из БД"

    def test_movie_crud_via_api_reflected_in_db(
        self,
        super_admin: User,
        db_helper: DBHelper,
        movie_data,
    ):
        """Создание, PATCH и удаление фильма через API синхронно отражаются в таблице movies."""
        create_resp = super_admin.api.movies_api.create_movie(movie_data, expected_status=201)
        created = CreateMovieResponse(**create_resp.json())

        try:
            db_movie = db_helper.movies.get_movie_by_id(created.id)
            assert db_movie is not None, "Созданный через API фильм отсутствует в БД"
            assert db_movie.name == movie_data["name"]
            assert db_movie.price == movie_data["price"]

            new_price = movie_data["price"] + 123
            super_admin.api.movies_api.patch_movie(created.id, {"price": new_price}, expected_status=200)

            db_helper.db_session.expire_all()
            updated_db_movie = db_helper.movies.get_movie_by_id(created.id)
            assert updated_db_movie is not None
            assert updated_db_movie.price == new_price

            super_admin.api.movies_api.delete_movie(created.id, expected_status=200)

            db_helper.db_session.expire_all()
            assert db_helper.movies.get_movie_by_id(created.id) is None, "Удалённый фильм остался в БД"
        finally:
            super_admin.api.movies_api.delete_movie(created.id, expected_status=[200, 404])

    def test_review_moderation_via_api_reflected_in_db(
        self,
        super_admin: User,
        common_user: User,
        db_helper: DBHelper,
        create_movie: int,
        review_data,
    ):
        """Создание и скрытие отзыва через API меняют флаг hidden в таблице reviews."""
        assert common_user.id is not None
        common_user.api.reviews_api.create_review(create_movie, review_data, expected_status=201)

        db_review = db_helper.reviews.get_review_by_ids(create_movie, common_user.id)
        assert db_review is not None, "Отзыв отсутствует в таблице reviews"
        assert db_review.text == review_data["text"]
        assert db_review.rating == review_data["rating"]
        assert db_review.hidden is False

        super_admin.api.reviews_api.hide_review(create_movie, common_user.id, expected_status=200)

        db_helper.db_session.expire_all()
        hidden_db_review = db_helper.reviews.get_review_by_ids(create_movie, common_user.id)
        assert hidden_db_review is not None
        assert hidden_db_review.hidden is True, "После скрытия через API флаг hidden в БД должен стать True"

    def test_payment_via_api_persisted_in_db(
        self,
        common_user: User,
        db_helper: DBHelper,
        create_movie: int,
        payment_request_data,
    ):
        """Успешная оплата через PaymentAPI создаёт транзакцию со статусом SUCCESS в таблице payments."""
        assert common_user.id is not None
        common_user.api.payment_api.create_payment(payment_request_data, expected_status=201)

        db_payments = db_helper.payments.get_payments_by_user_and_movie(common_user.id, create_movie)
        assert len(db_payments) == 1, "В таблице payments должна появиться ровно одна запись о платеже"
        assert db_payments[0].status == PaymentStatus.SUCCESS
        assert db_payments[0].amount == payment_request_data["amount"]
