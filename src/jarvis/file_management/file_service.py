from pathlib import Path


class FileService:
    """Handles basic text-file operations for JARVIS."""

    def __init__(self, data_directory: Path):
        self.data_directory = data_directory
        self.data_directory.mkdir(parents=True, exist_ok=True)

    def save_text(self, filename: str, content: str) -> Path:
        file_path = self.data_directory / filename
        file_path.write_text(content, encoding="utf-8")
        return file_path

    def read_text(self, filename: str) -> str:
        file_path = self.data_directory / filename
        return file_path.read_text(encoding="utf-8")