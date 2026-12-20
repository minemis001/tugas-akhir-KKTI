"""Konfigurasi dari environment / file .env (tanpa dependensi tambahan).

Passphrase TIDAK boleh ditulis langsung di kode. Sumbernya hanya:
  1. variabel environment BENCHMARK_PASSPHRASE (boleh lewat file .env), atau
  2. prompt interaktif (getpass) jika variabel tidak ada.
"""
from __future__ import annotations

import getpass
import os
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLACEHOLDER_PASSPHRASE = "ubah_dengan_passphrase_uji"


def load_env(path: Path | str | None = None) -> None:
    """Baca file .env sederhana (KEY=VALUE). Nilai environment yang sudah ada tidak ditimpa."""
    env_path = Path(path) if path else ROOT / ".env"
    if not env_path.is_file():
        return
    for raw in env_path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


@dataclass(frozen=True)
class KdfParams:
    """Parameter Argon2id (RFC 9106)."""

    time_cost: int = 3
    memory_cost_kib: int = 65536  # 64 MiB
    parallelism: int = 4


def kdf_params_from_env() -> KdfParams:
    return KdfParams(
        time_cost=int(os.environ.get("ARGON2_TIME_COST", 3)),
        memory_cost_kib=int(os.environ.get("ARGON2_MEMORY_COST_KIB", 65536)),
        parallelism=int(os.environ.get("ARGON2_PARALLELISM", 4)),
    )


def get_passphrase() -> str:
    """Ambil passphrase dari environment, atau tanyakan secara interaktif."""
    value = os.environ.get("BENCHMARK_PASSPHRASE")
    if value is None:
        value = getpass.getpass("Passphrase uji (tidak ditampilkan): ")
    if not value:
        raise SystemExit("Passphrase kosong. Isi BENCHMARK_PASSPHRASE di .env atau ketik saat diminta.")
    if value == PLACEHOLDER_PASSPHRASE:
        raise SystemExit(
            "BENCHMARK_PASSPHRASE masih berisi placeholder dari .env.example. "
            "Ganti dengan passphrase uji milik Anda sendiri."
        )
    return value
