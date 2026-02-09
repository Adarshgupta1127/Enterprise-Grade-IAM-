"""
Demo: insert(key, value) and search(key) with B+ tree and 4KB pages.
Run from repo root: python -m storage_engine.demo
"""
import os
import tempfile
from pathlib import Path

from storage_engine import StorageEngine, VAL_SIZE


def main() -> None:
    fd, path_str = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    path = Path(path_str)
    try:
        with StorageEngine(path) as engine:
            engine.insert(42, b"hello")
            engine.insert(10, b"world")
            engine.insert(100, b"foo")
            assert engine.search(42) == b"hello"
            assert engine.search(10) == b"world"
            assert engine.search(100) == b"foo"
            assert engine.search(99) is None

        with StorageEngine(path) as engine:
            assert engine.search(42) == b"hello"
            assert engine.search(10) == b"world"
            assert engine.search(100) == b"foo"

        # Stress: fresh engine, 200 keys to trigger splits
        path2 = Path(path_str + ".2")
        with StorageEngine(path2) as engine:
            for i in range(200):
                engine.insert(i, f"val_{i}".encode().ljust(VAL_SIZE, b"\x00")[:VAL_SIZE])
            missing = [i for i in range(200) if engine.search(i) is None]
            assert not missing, f"missing keys: {missing[:20]}..."
            for i in range(200):
                v = engine.search(i)
                got = v.rstrip(b"\x00")
                want = f"val_{i}".encode()
                assert got == want, f"key {i}: got {got!r} want {want!r}"
        path2.unlink(missing_ok=True)

        print("OK: insert/search, persistence, and B+ tree splits")
    finally:
        path.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
