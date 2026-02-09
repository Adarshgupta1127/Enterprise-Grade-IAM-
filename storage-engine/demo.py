"""
Demo: same as storage_engine/demo.py. Run from repo root: python -m storage_engine.demo
"""


def main() -> None:
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
        path = Path(f.name)
    try:
        with StorageEngine(path) as engine:
            engine.insert(42, b"hello")
            engine.insert(10, b"world")
            engine.insert(100, b"foo")
            assert engine.search(42) == b"hello"
            assert engine.search(10) == b"world"
            assert engine.search(100) == b"foo"
            assert engine.search(99) is None

        # Reopen and verify persistence
        with StorageEngine(path) as engine:
            engine.open(create=False)
            assert engine.search(42) == b"hello"
            assert engine.search(10) == b"world"
            assert engine.search(100) == b"foo"
            engine.close()

        # Stress: many keys to trigger splits
        with StorageEngine(path) as engine:
            for i in range(200):
                engine.insert(i, f"val_{i}".encode().ljust(VAL_SIZE, b"\x00")[:VAL_SIZE])
            for i in range(200):
                v = engine.search(i)
                assert v is not None and v.rstrip(b"\x00") == f"val_{i}".encode()

        print("OK: insert/search and persistence and splits")
    finally:
        path.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
