"""Object storage abstraction.

Originals are immutable: keys are content-addressed by checksum so re-uploading
the same bytes is idempotent. The local backend is the default; an S3-compatible
backend can be added behind the same protocol.
"""

from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Protocol

from app.core.config import Settings


class StorageBackend(Protocol):
    async def save(self, object_key: str, data: bytes) -> None: ...

    async def load(self, object_key: str) -> bytes: ...

    async def delete(self, object_key: str) -> None: ...


class LocalStorageBackend:
    """Filesystem-backed storage rooted at ``settings.upload_dir``."""

    def __init__(self, root: str) -> None:
        self._root = Path(root)
        self._root.mkdir(parents=True, exist_ok=True)

    def _path(self, object_key: str) -> Path:
        # object_key is content-addressed (hex checksum + extension); no traversal.
        safe = object_key.replace("/", "_")
        return self._root / safe

    async def save(self, object_key: str, data: bytes) -> None:
        await asyncio.to_thread(self._path(object_key).write_bytes, data)

    async def load(self, object_key: str) -> bytes:
        return await asyncio.to_thread(self._path(object_key).read_bytes)

    async def delete(self, object_key: str) -> None:
        path = self._path(object_key)
        await asyncio.to_thread(lambda: path.unlink(missing_ok=True))


def build_storage_backend(settings: Settings) -> StorageBackend:
    """Construct the configured storage backend."""
    # Only the local backend ships today; S3 slots in here behind the protocol.
    return LocalStorageBackend(settings.upload_dir)
