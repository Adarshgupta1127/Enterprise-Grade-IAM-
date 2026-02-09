"""
Mini Storage Engine: file-backed store with B+ tree index.
insert(key, value) / search(key). Page abstraction (4KB), no SQL, no concurrency, no network.
"""
from pathlib import Path

from .constants import VAL_SIZE
from .page import Pager
from .btree import insert as btree_insert, search as btree_search


class StorageEngine:
    """
    Tiny database core: fixed-size pages, B+ tree index.
    Keys are int64; values are bytes (max VAL_SIZE, padded).
    """

    def __init__(self, path: str | Path):
        self.path = Path(path)
        self._pager: Pager | None = None

    def open(self, create: bool = True) -> None:
        self._pager = Pager(self.path)
        self._pager.open(create=create)

    def close(self) -> None:
        if self._pager:
            self._pager.close()
            self._pager = None

    def insert(self, key: int, value: bytes) -> None:
        """Insert (key, value). Value is truncated/padded to VAL_SIZE."""
        if self._pager is None:
            raise RuntimeError("Engine not open")
        if len(value) > VAL_SIZE:
            value = value[:VAL_SIZE]
        btree_insert(self._pager, key, value)

    def search(self, key: int) -> bytes | None:
        """Return value for key, or None if not found."""
        if self._pager is None:
            raise RuntimeError("Engine not open")
        return btree_search(self._pager, key)

    def __enter__(self) -> "StorageEngine":
        self.open()
        return self

    def __exit__(self, *args: object) -> None:
        self.close()
