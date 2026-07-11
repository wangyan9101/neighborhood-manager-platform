from abc import ABC, abstractmethod
from pathlib import Path
from typing import BinaryIO

from fastapi.responses import FileResponse


class StorageService(ABC):
    @abstractmethod
    def save(self, stream: BinaryIO, extension: str) -> tuple[str, int, str]: ...

    @abstractmethod
    def open(self, storage_key: str) -> BinaryIO: ...

    @abstractmethod
    def delete(self, storage_key: str) -> None: ...

    @abstractmethod
    def exists(self, storage_key: str) -> bool: ...

    @abstractmethod
    def get_path(self, storage_key: str) -> Path: ...

    @abstractmethod
    def get_download_response(self, storage_key: str, filename: str, media_type: str) -> FileResponse: ...

