"""Generator data SINTETIS: ekspor chat (JSON) dan jurnal (Markdown).

Seluruh isi dibuat acak dari daftar kata dan nama fiktif; tidak ada data pribadi asli.
Seed tetap, jadi data yang sama dapat dibuat ulang (reprodusibel).
"""
from __future__ import annotations

import json
import random
from pathlib import Path

DEFAULT_SEED = 42

_NAMES = ["Alya", "Bima", "Citra", "Dimas", "Eka", "Fajar", "Gita", "Hana"]
_WORDS = (
    "pagi siang malam kuliah tugas kelompok laporan ujian jadwal kampus kantin perpustakaan "
    "hujan cerah macet buku catatan ide proyek rencana besok kemarin lupa ingat senang capek "
    "makan kopi teman keluarga liburan pantai gunung kamera musik lagu film baca tulis belajar "
    "kode program server jaringan data laptop baterai charger deadline revisi sidang seminar "
    "olahraga lari tidur bangun sarapan belanja dompet tiket kereta bus motor jalan toko"
).split()
_MOODS = ["tenang", "lelah", "senang", "cemas", "biasa saja", "semangat"]


def _sentence_pool(rng: random.Random, n: int = 4000) -> list[str]:
    pool = []
    for _ in range(n):
        k = rng.randint(6, 20)
        pool.append(" ".join(rng.choice(_WORDS) for _ in range(k)).capitalize() + ".")
    return pool


def make_chat_export(size: int, seed: int = DEFAULT_SEED) -> bytes:
    """Ekspor chat sintetis berformat JSON, dipotong tepat `size` byte."""
    rng = random.Random(seed)
    pool = [json.dumps(s, ensure_ascii=False) for s in _sentence_pool(rng)]
    parts = ['{"export": "synthetic-chat", "messages": [\n']
    total = len(parts[0])
    i = 0
    while total < size:
        sender = _NAMES[rng.randrange(len(_NAMES))]
        entry = f'  {{"id": {i}, "ts": {1700000000 + i * 37}, "from": "{sender}", "text": {rng.choice(pool)}}},\n'
        parts.append(entry)
        total += len(entry.encode("utf-8"))
        i += 1
    return "".join(parts).encode("utf-8")[:size]


def make_journal(size: int, seed: int = DEFAULT_SEED) -> bytes:
    """Catatan jurnal sintetis berformat Markdown, dipotong tepat `size` byte."""
    rng = random.Random(seed + 1)
    pool = _sentence_pool(rng, 2000)
    parts = ["# Jurnal Sintetis\n\n"]
    total = len(parts[0])
    day = 0
    while total < size:
        mood = _MOODS[rng.randrange(len(_MOODS))]
        paragraph = " ".join(rng.choice(pool) for _ in range(rng.randint(3, 8)))
        entry = f"## Hari {day:05d} (suasana: {mood})\n\n{paragraph}\n\n"
        parts.append(entry)
        total += len(entry.encode("utf-8"))
        day += 1
    return "".join(parts).encode("utf-8")[:size]


def make_archive(size: int, seed: int = DEFAULT_SEED) -> bytes:
    """Arsip campuran: separuh ekspor chat, separuh jurnal, total tepat `size` byte.

    Catatan: dipotong pada batas byte, jadi JSON-nya tidak selalu valid secara sintaks.
    Untuk benchmark hal ini tidak masalah (yang diukur adalah byte, bukan strukturnya).
    """
    half = size // 2
    return make_chat_export(half, seed) + make_journal(size - half, seed)


def write_samples(out_dir: Path, sizes: dict[str, int], seed: int = DEFAULT_SEED) -> list[Path]:
    """Tulis arsip sintetis ke disk (opsional, untuk inspeksi manual)."""
    out_dir.mkdir(parents=True, exist_ok=True)
    written = []
    for label, size in sizes.items():
        path = out_dir / f"arsip_sintetis_{label}.bin"
        path.write_bytes(make_archive(size, seed))
        written.append(path)
    return written
