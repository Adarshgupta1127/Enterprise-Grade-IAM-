"""
Page abstraction: fixed-size blocks backed by a file.
Disk I/O is done in full pages (read/write one block at a time).
"""
import struct
from pathlib import Path

from .constants import PAGE_SIZE, HEADER_PAGE_ID, FIRST_DATA_PAGE_ID


class Page:
    """One 4KB page: raw bytes, read/write at file offset = page_id * PAGE_SIZE."""

    __slots__ = ("page_id", "data")

    def __init__(self, page_id: int, data: bytes | None = None):
        self.page_id = page_id
        self.data = bytearray(data) if data is not None else bytearray(PAGE_SIZE)

    def ensure_size(self) -> None:
        if len(self.data) < PAGE_SIZE:
            self.data.extend(bytes(PAGE_SIZE - len(self.data)))
        elif len(self.data) > PAGE_SIZE:
            self.data = self.data[:PAGE_SIZE]

    def read_at(self, offset: int, size: int) -> bytes:
        return bytes(self.data[offset : offset + size])

    def write_at(self, offset: int, blob: bytes) -> None:
        end = offset + len(blob)
        if end > len(self.data):
            self.data.extend(bytes(end - len(self.data)))
        self.data[offset:end] = blob

    def to_bytes(self) -> bytes:
        self.ensure_size()
        return bytes(self.data[:PAGE_SIZE])


class Pager:
    """
    File-backed pager. Allocates pages and reads/writes them in full blocks.
    Page ID 0 = header; page IDs 1, 2, ... = data pages.
    """

    MAGIC = b"B+STORE"
    HEADER_FMT = "<7sIIH"  # magic, root_id, next_page_id, order
    HEADER_SIZE = 7 + 4 + 4 + 2  # 17

    def __init__(self, path: str | Path):
        self.path = Path(path)
        self._file = None
        self.root_id: int = 0
        self.next_page_id: int = FIRST_DATA_PAGE_ID
        self.order: int = 32

    def open(self, create: bool = True) -> None:
        exists = self.path.exists()
        if create and not exists:
            self._file = open(self.path, "wb+")
            self._file.truncate(0)
            self._write_header()
        else:
            self._file = open(self.path, "r+b")
            if self._file.seek(0, 2) < self.HEADER_SIZE:  # file too small
                self._file.truncate(0)
                self._write_header()
            else:
                self._read_header()

    def close(self) -> None:
        if self._file:
            self._write_header()
            self._file.close()
            self._file = None

    def _offset(self, page_id: int) -> int:
        return page_id * PAGE_SIZE

    def _read_header(self) -> None:
        self._file.seek(0)
        raw = self._file.read(self.HEADER_SIZE)
        magic, self.root_id, self.next_page_id, self.order = struct.unpack(
            self.HEADER_FMT, raw[: self.HEADER_SIZE]
        )
        if magic != self.MAGIC:
            raise ValueError("Invalid store file (bad magic)")

    def _write_header(self) -> None:
        self._file.seek(0)
        self._file.write(
            struct.pack(
                self.HEADER_FMT,
                self.MAGIC,
                self.root_id,
                self.next_page_id,
                self.order,
            )
        )
        self._file.flush()

    def read_page(self, page_id: int) -> Page:
        self._file.seek(self._offset(page_id))
        data = self._file.read(PAGE_SIZE)
        if len(data) < PAGE_SIZE:
            data = data + bytes(PAGE_SIZE - len(data))
        return Page(page_id, data)

    def write_page(self, page: Page) -> None:
        self._file.seek(self._offset(page.page_id))
        page.ensure_size()
        self._file.write(page.to_bytes())
        self._file.flush()

    def allocate_page(self) -> int:
        page_id = self.next_page_id
        self.next_page_id += 1
        self._file.seek(0, 2)
        end = self._file.tell()
        needed = self._offset(page_id) + PAGE_SIZE
        if needed > end:
            self._file.truncate(needed)
        return page_id

    def __enter__(self) -> "Pager":
        self.open()
        return self

    def __exit__(self, *args: object) -> None:
        self.close()
