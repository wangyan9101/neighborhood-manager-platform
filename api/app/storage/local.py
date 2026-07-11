import hashlib
import shutil
import uuid
from pathlib import Path
from typing import BinaryIO

from fastapi.responses import FileResponse

from app.core.config import settings
from app.storage.base import StorageService


class LocalStorageService(StorageService):
    def __init__(self, root: Path | None = None, max_bytes: int | None = None):
        self.root = (root or settings.storage_root).resolve()
        self.root.mkdir(parents=True, exist_ok=True)
        self.max_bytes = max_bytes or settings.max_upload_size_bytes

    def _safe_path(self, storage_key: str) -> Path:
        if not storage_key or Path(storage_key).name != storage_key or ".." in storage_key:
            raise ValueError("非法存储路径")
        path = (self.root / storage_key).resolve()
        if path.parent != self.root:
            raise ValueError("非法存储路径")
        return path

    def save(self, stream: BinaryIO, extension: str) -> tuple[str, int, str]:
        extension = extension.lower().lstrip(".")
        storage_key = f"{uuid.uuid4().hex}.{extension}" if extension else uuid.uuid4().hex
        path = self._safe_path(storage_key)
        digest = hashlib.sha256()
        size = 0
        try:
            with path.open("xb") as target:
                while chunk := stream.read(1024 * 1024):
                    size += len(chunk)
                    if size > self.max_bytes:
                        raise ValueError(f"文件超过 {settings.max_upload_size_mb}MB 限制")
                    digest.update(chunk)
                    target.write(chunk)
        except Exception:
            path.unlink(missing_ok=True)
            raise
        return storage_key, size, digest.hexdigest()

    def open(self, storage_key: str) -> BinaryIO:
        return self._safe_path(storage_key).open("rb")

    def delete(self, storage_key: str) -> None:
        self._safe_path(storage_key).unlink(missing_ok=True)

    def exists(self, storage_key: str) -> bool:
        return self._safe_path(storage_key).is_file()

    def get_path(self, storage_key: str) -> Path:
        path = self._safe_path(storage_key)
        if not path.is_file():
            raise FileNotFoundError(storage_key)
        return path

    def get_download_response(self, storage_key: str, filename: str, media_type: str) -> FileResponse:
        safe_name = Path(filename).name.replace('"', "").replace("\r", "").replace("\n", "")
        return FileResponse(self.get_path(storage_key), media_type=media_type, filename=safe_name)


storage_service = LocalStorageService()
