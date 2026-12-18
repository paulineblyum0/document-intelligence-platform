import uuid
from pathlib import Path

from app.core.config import settings


class LocalStorage:
    def __init__(self, root: Path):
        self.root = root
        self.root.mkdir(parents=True, exist_ok=True)

    def _path(self, document_id: uuid.UUID) -> Path:
        return self.root / f"{document_id}.pdf"

    def save(self, document_id: uuid.UUID, data: bytes) -> None:
        self._path(document_id).write_bytes(data)

    def read(self, document_id: uuid.UUID) -> bytes:
        return self._path(document_id).read_bytes()

    def delete(self, document_id: uuid.UUID) -> None:
        self._path(document_id).unlink(missing_ok=True)

    def exists(self, document_id: uuid.UUID) -> bool:
        return self._path(document_id).exists()


def get_storage() -> LocalStorage:
    return LocalStorage(settings.upload_dir)
