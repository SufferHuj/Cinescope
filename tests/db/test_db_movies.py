import allure
import pytest

from utils.data_generator import faker


@allure.epic("Cinescope Database")
@allure.feature("Movies Table")
class TestDBMovies:
    """Класс тестов для работы с таблицей фильмов (movies) в PostgreSQL."""

    def test_db_movie_requests(self, db_helper, movie_test_data):
        """Тест базовых операций с фильмами через DBHelper."""
        created_movie = db_helper.movies.create_test_movie(movie_test_data)

        try:
            assert created_movie.id is not None
            assert created_movie.name == movie_test_data["name"]
            assert db_helper.movies.get_movie_by_id(created_movie.id) is not None
        finally:
            db_helper.cleanup_test_data([created_movie])

    @pytest.mark.smoke
    def test_movie_crud_operations(self, db_helper, movie_test_data):
        """Тест CRUD операций с фильмами."""
        created_movie = db_helper.movies.create_test_movie(movie_test_data)

        try:
            retrieved_movie = db_helper.movies.get_movie_by_id(created_movie.id)
            assert retrieved_movie is not None
            assert retrieved_movie.name == movie_test_data["name"]

            movie_by_name = db_helper.movies.get_movie_by_name(created_movie.name)
            assert movie_by_name is not None
            assert movie_by_name.id == created_movie.id

            assert db_helper.movies.movie_exists_by_name(created_movie.name)
        finally:
            db_helper.cleanup_test_data([created_movie])

    def test_movie_filtering_methods(self, db_helper, movie_test_data):
        """Тест методов фильтрации фильмов по жанру и диапазону цен."""
        tag = str(faker.uuid4())[:8]
        movie_data_1 = {**movie_test_data, "name": f"Фильм 1 - {tag}", "genre_id": 1, "price": 500}
        movie_data_2 = {**movie_test_data, "name": f"Фильм 2 - {tag}", "genre_id": 2, "price": 601}
        movie_data_3 = {**movie_test_data, "name": f"Фильм 3 - {tag}", "genre_id": 1, "price": 299}

        movie1 = db_helper.movies.create_test_movie(movie_data_1)
        movie2 = db_helper.movies.create_test_movie(movie_data_2)
        movie3 = db_helper.movies.create_test_movie(movie_data_3)

        try:
            genre_1_ids = {m.id for m in db_helper.movies.get_movies_by_genre(1)}
            assert movie1.id in genre_1_ids
            assert movie3.id in genre_1_ids
            assert movie2.id not in genre_1_ids

            price_range_ids = {m.id for m in db_helper.movies.get_movies_by_price_range(300, 600)}
            assert movie1.id in price_range_ids
            assert movie2.id not in price_range_ids
            assert movie3.id not in price_range_ids
        finally:
            db_helper.cleanup_test_data([movie1, movie2, movie3])

    def test_movie_count_methods(self, db_helper, movie_test_data):
        """Параллельно-безопасная проверка метода подсчёта фильмов."""
        created_movie = db_helper.movies.create_test_movie(movie_test_data)

        try:
            current_movies_count = db_helper.get_total_movies_count()
            assert isinstance(current_movies_count, int)
            assert current_movies_count >= 1
            assert db_helper.movies.movie_exists_by_name(created_movie.name)
        finally:
            db_helper.cleanup_test_data([created_movie])

        assert not db_helper.movies.movie_exists_by_name(created_movie.name)

    def test_movie_existence_check(self, db_helper, movie_test_data):
        """Тест проверки существования фильма до и после удаления."""
        fake_movie_name = f"Несуществующий фильм {faker.uuid4()}"
        assert not db_helper.movies.movie_exists_by_name(fake_movie_name)

        created_movie = db_helper.movies.create_test_movie(movie_test_data)
        movie_name = created_movie.name

        try:
            assert db_helper.movies.movie_exists_by_name(movie_name)
        finally:
            db_helper.movies.delete_movie(created_movie)

        assert not db_helper.movies.movie_exists_by_name(movie_name)
