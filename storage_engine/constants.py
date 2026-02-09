"""
Storage engine constants. Fixed-size pages like real DBs.
"""
PAGE_SIZE = 4096  # 4KB - cache-friendly, matches many filesystems
KEY_SIZE = 8      # int64 keys
VAL_SIZE = 64     # fixed value size (padding if shorter)
ORDER = 32        # B+ tree order (min keys per node except root: order-1)

# Derived
SLOT_SIZE = KEY_SIZE + VAL_SIZE  # 72 bytes per leaf entry
HEADER_PAGE_ID = 0
FIRST_DATA_PAGE_ID = 1
