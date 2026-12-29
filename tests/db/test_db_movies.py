import allure
import pytest

from utils.generators import faker


@allure.epic("Cinescope Database")
@allure.feature("Movies Table")
class TestDBMovies:
    def test_db_movie_requests(self, db, movie_test_data):
        """Созданный фильм доступен по ID."""
        created_movie = db.movies.create(movie_test_data)

        assert created_movie.id is not None
        assert created_movie.name == movie_test_data["name"]
        assert db.movies.get_by_id(created_movie.id) is not None

    @pytest.mark.smoke
    def test_movie_crud_operations(self, db, movie_test_data):
        """Поиск фильма по ID и названию."""
        created_movie = db.movies.create(movie_test_data)

        retrieved_movie = db.movies.get_by_id(created_movie.id)
        assert retrieved_movie is not None
        assert retrieved_movie.name == movie_test_data["name"]

        movie_by_name = db.movies.get_by_name(created_movie.name)
        assert movie_by_name is not None
        assert movie_by_name.id == created_movie.id

        assert db.movies.exists_by_name(created_movie.name)

    def test_movie_filtering_methods(self, db, movie_test_data):
        """Фильтрация по жанру и диапазону цен."""
        tag = str(faker.uuid4())[:8]
        movie_data_1 = {**movie_test_data, "name": f"Фильм 1 - {tag}", "genre_id": 1, "price": 500}
        movie_data_2 = {**movie_test_data, "name": f"Фильм 2 - {tag}", "genre_id": 2, "price": 601}
        movie_data_3 = {**movie_test_data, "name": f"Фильм 3 - {tag}", "genre_id": 1, "price": 299}

        movie1 = db.movies.create(movie_data_1)
        movie2 = db.movies.create(movie_data_2)
        movie3 = db.movies.create(movie_data_3)

        genre_1_ids = {m.id for m in db.movies.by_genre(1)}
        assert movie1.id in genre_1_ids
        assert movie3.id in genre_1_ids
        assert movie2.id not in genre_1_ids

        price_range_ids = {m.id for m in db.movies.by_price_range(300, 600)}
        assert movie1.id in price_range_ids
        assert movie2.id not in price_range_ids
        assert movie3.id not in price_range_ids

    def test_movie_count_methods(self, db, movie_test_data):
        """Подсчёт фильмов при параллельном запуске."""
        created_movie = db.movies.create(movie_test_data)

        current_movies_count = db.movies.count()
        assert isinstance(current_movies_count, int)
        assert current_movies_count >= 1
        assert db.movies.exists_by_name(created_movie.name)

        db.movies.delete(created_movie)
        assert not db.movies.exists_by_name(created_movie.name)

    def test_movie_existence_check(self, db, movie_test_data):
        """Поиск по названию до создания и после удаления фильма."""
        fake_movie_name = f"Несуществующий фильм {faker.uuid4()}"
        assert not db.movies.exists_by_name(fake_movie_name)

        created_movie = db.movies.create(movie_test_data)
        movie_name = created_movie.name

        assert db.movies.exists_by_name(movie_name)
        db.movies.delete(created_movie)

        assert not db.movies.exists_by_name(movie_name)
