from datetime import datetime
from pathlib import Path


class Tools:
    """Вспомогательные утилиты для работы с путями проекта и метками времени артефактов."""

    @staticmethod
    def project_dir() -> Path:
        """Возвращает корневую директорию проекта."""
        return Path(__file__).parent.parent

    @staticmethod
    def files_dir(nested_directory: str | None = None, filename: str | None = None) -> Path:
        """Возвращает путь к директории артефактов `files` (создаёт её при отсутствии) или к файлу внутри неё."""
        files_path = Tools.project_dir() / "files"
        if nested_directory:
            files_path = files_path / nested_directory
        files_path.mkdir(parents=True, exist_ok=True)

        if filename:
            return files_path / filename
        return files_path

    @staticmethod
    def get_timestamp() -> str:
        """Возвращает текущую временную метку в формате YYYY-MM-DD_HH-MM-SS."""
        return datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
