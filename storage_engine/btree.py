"""
B+ tree on top of pager. Pointer-heavy logic: child page IDs, next-leaf links.
Why DBs use B+ trees: few large I/Os, sequential leaf scans, predictable depth.
"""
import struct

from .constants import (
    PAGE_SIZE,
    KEY_SIZE,
    VAL_SIZE,
    SLOT_SIZE,
    ORDER,
    HEADER_PAGE_ID,
    FIRST_DATA_PAGE_ID,
)
from .page import Page, Pager

LEAF = 1
INTERNAL = 2
LEAF_HEADER = 1 + 2 + 4
INTERNAL_HEADER = 1 + 2
INTERNAL_SLOT = 4 + 8


def _pack_key(k: int) -> bytes:
    return struct.pack("q", k)


def _unpack_key(b: bytes) -> int:
    return struct.unpack("q", b[:KEY_SIZE])[0]


def _pack_value(v: bytes) -> bytes:
    return v[:VAL_SIZE].ljust(VAL_SIZE, b"\x00") if len(v) <= VAL_SIZE else v[:VAL_SIZE]


def _unpack_value(b: bytes) -> bytes:
    return b.rstrip(b"\x00")


def leaf_num_keys(page: Page) -> int:
    return struct.unpack("<H", page.read_at(1, 2))[0]


def leaf_set_num_keys(page: Page, n: int) -> None:
    page.write_at(1, struct.pack("<H", n))


def leaf_next_leaf(page: Page) -> int:
    return struct.unpack("<I", page.read_at(3, 4))[0]


def leaf_set_next_leaf(page: Page, page_id: int) -> None:
    page.write_at(3, struct.pack("<I", page_id))


def leaf_entry_offset(i: int) -> int:
    return LEAF_HEADER + i * SLOT_SIZE


def leaf_get_key(page: Page, i: int) -> int:
    return _unpack_key(page.read_at(leaf_entry_offset(i), KEY_SIZE))


def leaf_get_value(page: Page, i: int) -> bytes:
    return _unpack_value(page.read_at(leaf_entry_offset(i) + KEY_SIZE, VAL_SIZE))


def leaf_set_entry(page: Page, i: int, key: int, value: bytes) -> None:
    off = leaf_entry_offset(i)
    page.write_at(off, _pack_key(key))
    page.write_at(off + KEY_SIZE, _pack_value(value))


def leaf_max_keys() -> int:
    return (PAGE_SIZE - LEAF_HEADER) // SLOT_SIZE


def internal_num_keys(page: Page) -> int:
    return struct.unpack("<H", page.read_at(1, 2))[0]


def internal_set_num_keys(page: Page, n: int) -> None:
    page.write_at(1, struct.pack("<H", n))


def internal_child_offset(i: int) -> int:
    return INTERNAL_HEADER + i * INTERNAL_SLOT


def internal_get_child(page: Page, i: int) -> int:
    return struct.unpack("<I", page.read_at(internal_child_offset(i), 4))[0]


def internal_get_key(page: Page, i: int) -> int:
    return _unpack_key(page.read_at(internal_child_offset(i) + 4, KEY_SIZE))


def internal_set_slot(page: Page, i: int, child_id: int, key: int) -> None:
    off = internal_child_offset(i)
    page.write_at(off, struct.pack("<I", child_id))
    page.write_at(off + 4, _pack_key(key))


def internal_set_last_child(page: Page, n: int, child_id: int) -> None:
    page.write_at(INTERNAL_HEADER + n * INTERNAL_SLOT, struct.pack("<I", child_id))


def is_leaf(page: Page) -> bool:
    return page.data[0] == LEAF


def create_leaf(pager: Pager, next_leaf_id: int = 0) -> Page:
    page_id = pager.allocate_page()
    page = Page(page_id)
    page.data[0] = LEAF
    leaf_set_num_keys(page, 0)
    leaf_set_next_leaf(page, next_leaf_id)
    return page


def create_internal(pager: Pager) -> Page:
    page_id = pager.allocate_page()
    page = Page(page_id)
    page.data[0] = INTERNAL
    internal_set_num_keys(page, 0)
    return page


def search(pager: Pager, key: int) -> bytes | None:
    root_id = pager.root_id
    if root_id == 0:
        return None
    page = pager.read_page(root_id)
    while not is_leaf(page):
        n = internal_num_keys(page)
        i = 0
        while i < n and key >= internal_get_key(page, i):
            i += 1
        page = pager.read_page(internal_get_child(page, i))
    n = leaf_num_keys(page)
    lo, hi = 0, n - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        k = leaf_get_key(page, mid)
        if k == key:
            return leaf_get_value(page, mid)
        if key < k:
            hi = mid - 1
        else:
            lo = mid + 1
    return None


def _leaf_insert_sorted(page: Page, key: int, value: bytes) -> bool:
    n = leaf_num_keys(page)
    for i in range(n):
        k = leaf_get_key(page, i)
        if k == key:
            leaf_set_entry(page, i, key, value)
            return True
        if key < k:
            for j in range(n, i, -1):
                leaf_set_entry(page, j, leaf_get_key(page, j - 1), leaf_get_value(page, j - 1))
            leaf_set_entry(page, i, key, value)
            leaf_set_num_keys(page, n + 1)
            return True
    leaf_set_entry(page, n, key, value)
    leaf_set_num_keys(page, n + 1)
    return True


def _leaf_split(pager: Pager, page: Page, key: int, value: bytes) -> tuple[Page, int, Page]:
    n = leaf_num_keys(page)
    all_keys = [leaf_get_key(page, i) for i in range(n)]
    all_vals = [leaf_get_value(page, i) for i in range(n)]
    for i in range(len(all_keys)):
        if key <= all_keys[i]:
            all_keys.insert(i, key)
            all_vals.insert(i, value)
            break
    else:
        all_keys.append(key)
        all_vals.append(value)
    n = len(all_keys)
    mid = (n + 1) // 2
    promote_key = all_keys[mid]
    for i in range(leaf_num_keys(page)):
        leaf_set_entry(page, i, 0, b"")
    leaf_set_num_keys(page, 0)
    for i in range(mid):
        leaf_set_entry(page, i, all_keys[i], all_vals[i])
    leaf_set_num_keys(page, mid)
    right = create_leaf(pager, leaf_next_leaf(page))
    leaf_set_next_leaf(page, right.page_id)
    for i in range(mid, n):
        leaf_set_entry(right, i - mid, all_keys[i], all_vals[i])
    leaf_set_num_keys(right, n - mid)
    return page, promote_key, right


def _internal_insert(pager: Pager, page: Page, child_id: int, key: int) -> None:
    n = internal_num_keys(page)
    last_child = internal_get_child(page, n)
    i = 0
    while i < n and key >= internal_get_key(page, i):
        i += 1
    for j in range(n, i, -1):
        internal_set_slot(page, j, internal_get_child(page, j - 1), internal_get_key(page, j - 1))
    internal_set_slot(page, i, child_id, key)
    internal_set_last_child(page, n + 1, last_child)
    internal_set_num_keys(page, n + 1)


def _internal_split(pager: Pager, page: Page, new_child_id: int, new_key: int) -> tuple[Page, int, Page]:
    n = internal_num_keys(page)
    children = [internal_get_child(page, i) for i in range(n + 1)]
    keys = [internal_get_key(page, i) for i in range(n)]
    i = 0
    while i < len(keys) and new_key >= keys[i]:
        i += 1
    keys.insert(i, new_key)
    children.insert(i + 1, new_child_id)
    n = len(keys)
    mid = n // 2
    promote_key = keys[mid]
    internal_set_num_keys(page, 0)
    for j in range(mid):
        internal_set_slot(page, j, children[j], keys[j])
    internal_set_last_child(page, mid, children[mid])
    internal_set_num_keys(page, mid)
    right = create_internal(pager)
    for j in range(mid + 1, n):
        internal_set_slot(right, j - (mid + 1), children[j], keys[j])
    internal_set_last_child(right, n - (mid + 1), children[n])
    internal_set_num_keys(right, n - (mid + 1))
    return page, promote_key, right


def insert(pager: Pager, key: int, value: bytes) -> None:
    value = value[:VAL_SIZE].ljust(VAL_SIZE, b"\x00")[:VAL_SIZE]
    if pager.root_id == 0:
        root = create_leaf(pager, 0)
        leaf_set_entry(root, 0, key, value)
        leaf_set_num_keys(root, 1)
        pager.write_page(root)
        pager.root_id = root.page_id
        return
    root = pager.read_page(pager.root_id)
    result = _insert_into(pager, root, key, value)
    if result is not None:
        left, promote_key, right = result
        new_root = create_internal(pager)
        internal_set_slot(new_root, 0, left.page_id, promote_key)
        internal_set_last_child(new_root, 1, right.page_id)
        internal_set_num_keys(new_root, 1)
        pager.write_page(left)
        pager.write_page(right)
        pager.write_page(new_root)
        pager.root_id = new_root.page_id
    else:
        pager.write_page(root)


def _insert_into(pager: Pager, page: Page, key: int, value: bytes) -> tuple[Page, int, Page] | None:
    if is_leaf(page):
        if leaf_num_keys(page) < leaf_max_keys():
            _leaf_insert_sorted(page, key, value)
            return None
        left, promote_key, right = _leaf_split(pager, page, key, value)
        pager.write_page(left)
        pager.write_page(right)
        return left, promote_key, right
    n = internal_num_keys(page)
    i = 0
    while i < n and key >= internal_get_key(page, i):
        i += 1
    child = pager.read_page(internal_get_child(page, i))
    result = _insert_into(pager, child, key, value)
    if result is None:
        pager.write_page(child)
        return None
    left, promote_key, right = result
    if n < 2 * ORDER - 1:
        _internal_insert(pager, page, right.page_id, promote_key)
        pager.write_page(page)
        return None
    left_inner, prom2, right_inner = _internal_split(pager, page, right.page_id, promote_key)
    pager.write_page(left_inner)
    pager.write_page(right_inner)
    return left_inner, prom2, right_inner
