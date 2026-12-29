from datetime import datetime
from pathlib import Path


def artifact_path(directory: str, filename: str) -> Path:
    folder = Path(__file__).resolve().parents[1] / "files" / directory
    folder.mkdir(parents=True, exist_ok=True)
    return folder / filename


def timestamp() -> str:
    return datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
