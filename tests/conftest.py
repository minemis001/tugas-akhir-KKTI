"""Konfigurasi pytest: tambahkan src/ ke sys.path dan sediakan fixture bersama."""
import os
import secrets
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from config import KdfParams  # noqa: E402

# Parameter Argon2id ringan KHUSUS pengujian agar tes cepat. Benchmark memakai parameter dari .env.
FAST_KDF = KdfParams(time_cost=1, memory_cost_kib=8192, parallelism=1)


@pytest.fixture
def kdf():
    return FAST_KDF


@pytest.fixture
def passphrase():
    """Passphrase acak per tes; tidak ada passphrase yang ditulis di kode."""
    return secrets.token_urlsafe(24)


@pytest.fixture
def full_t1():
    """Set KKTI_FULL_T1=1 untuk menjalankan T1 dengan 50 MB pada Ascon juga (sekitar 5 menit)."""
    return os.environ.get("KKTI_FULL_T1") == "1"
