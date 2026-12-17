import allure

from utils.data_generator import faker


@allure.epic("Cinescope Database")
@allure.feature("Genres Table")
class TestDBGenres:
    """Класс тестов для работы с таблицей жанров (genres) в PostgreSQL."""

    def test_genre_crud_operations(self, db_helper):
        """Тест базовых CRUD операций с жанрами."""
        genre_data = {
            "name": f"Test Genre {faker.word()}_{str(faker.uuid4())[:8]}",
        }
        created_genre = db_helper.genres.create_test_genre(genre_data)

        try:
            retrieved_genre = db_helper.genres.get_genre_by_id(created_genre.id)
            assert retrieved_genre is not None
            assert retrieved_genre.name == genre_data["name"]

            genre_by_name = db_helper.genres.get_genre_by_name(created_genre.name)
            assert genre_by_name is not None
            assert genre_by_name.id == created_genre.id

            assert db_helper.genres.genre_exists_by_name(created_genre.name)

            fake_genre_id = faker.random_int(min=100000, max=999999)
            assert db_helper.genres.get_genre_by_id(fake_genre_id) is None

            fake_genre_name = f"NonExistent Genre {faker.uuid4()}"
            assert db_helper.genres.get_genre_by_name(fake_genre_name) is None
            assert not db_helper.genres.genre_exists_by_name(fake_genre_name)
        finally:
            db_helper.cleanup_test_data([created_genre])

    def test_genre_deletion(self, db_helper):
        """Тест удаления жанров."""
        genre_data = {"name": f"To Delete Genre {faker.word()}_{str(faker.uuid4())[:8]}"}

        genre_to_delete = db_helper.genres.create_test_genre(genre_data)
        genre_id = genre_to_delete.id
        genre_name = genre_to_delete.name

        db_helper.genres.delete_genre(genre_to_delete)

        assert db_helper.genres.get_genre_by_id(genre_id) is None
        assert db_helper.genres.get_genre_by_name(genre_name) is None
