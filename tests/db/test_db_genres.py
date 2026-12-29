import allure

from utils.generators import faker


@allure.epic("Cinescope Database")
@allure.feature("Genres Table")
class TestDBGenres:
    def test_genre_crud_operations(self, db):
        """Поиск жанра по ID и названию."""
        genre_data = {
            "name": f"Test Genre {faker.word()}_{str(faker.uuid4())[:8]}",
        }
        created_genre = db.genres.create(genre_data)

        retrieved_genre = db.genres.get_by_id(created_genre.id)
        assert retrieved_genre is not None
        assert retrieved_genre.name == genre_data["name"]

        genre_by_name = db.genres.get_by_name(created_genre.name)
        assert genre_by_name is not None
        assert genre_by_name.id == created_genre.id

        assert db.genres.exists_by_name(created_genre.name)

        fake_genre_id = faker.random_int(min=100000, max=999999)
        assert db.genres.get_by_id(fake_genre_id) is None

        fake_genre_name = f"NonExistent Genre {faker.uuid4()}"
        assert db.genres.get_by_name(fake_genre_name) is None
        assert not db.genres.exists_by_name(fake_genre_name)

    def test_genre_deletion(self, db):
        """Удалённый жанр больше не находится по ID и названию."""
        genre_data = {"name": f"To Delete Genre {faker.word()}_{str(faker.uuid4())[:8]}"}

        genre_to_delete = db.genres.create(genre_data)
        genre_id = genre_to_delete.id
        genre_name = genre_to_delete.name

        db.genres.delete(genre_to_delete)

        assert db.genres.get_by_id(genre_id) is None
        assert db.genres.get_by_name(genre_name) is None
