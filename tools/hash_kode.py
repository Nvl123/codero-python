"""Buat hash SHA-256 untuk kode akses week di manifest.

Pemakaian:
    python tools/hash_kode.py KODE_RAHASIA

Salin hasilnya ke field `access.code_hash` pada `weeks/manifest.json`
di repo private `codero-weeks`.
"""

from __future__ import annotations

import hashlib
import sys


def main() -> int:
    if len(sys.argv) < 2 or not sys.argv[1].strip():
        print("Pemakaian: python tools/hash_kode.py KODE_RAHASIA")
        return 1
    code = sys.argv[1]
    print(hashlib.sha256(code.encode("utf-8")).hexdigest())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
