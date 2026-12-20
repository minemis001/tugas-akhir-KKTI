"""Benchmark AEAD: AES-256-GCM, ChaCha20-Poly1305, Ascon-AEAD128.

Desain eksperimen:
  - data sintetis (arsip chat + jurnal), isi sama untuk semua algoritma pada ukuran yang sama;
  - setiap (algoritma, ukuran) diulang N kali (default 10); nonce baru tiap ulangan;
  - 1x pemanasan (data 64 KiB, tidak dicatat) sebelum pengukuran;
  - waktu enkripsi dan dekripsi diukur terpisah dengan time.perf_counter;
  - setiap hasil dekripsi dicek dengan SHA-256 terhadap data asli; jika beda, benchmark dihentikan;
  - throughput = ukuran_MB / waktu_detik, dengan 1 MB = 2**20 byte, 1 KB = 2**10 byte;
  - Argon2id (penurunan kunci) dilakukan sekali per (algoritma, ukuran) DI LUAR pengukuran.
"""
from __future__ import annotations

import csv
import gc
import re
import statistics
import sys
import time
from pathlib import Path

from config import KdfParams
from crypto_core import (ALGORITHMS, SPECS, decrypt, derive_key, encrypt, make_aad,
                         new_nonce, new_salt, sha256_hex)
from datagen import make_archive

MB = 2 ** 20
DEFAULT_SIZES = ["1KB", "1MB", "50MB"]
RAW_FIELDS = ["algorithm", "size_label", "size_bytes", "rep", "enc_time_s", "dec_time_s",
              "enc_mbps", "dec_mbps", "verified"]
SUMMARY_FIELDS = ["algorithm", "size_label", "size_bytes", "n",
                  "enc_time_mean_s", "enc_time_std_s", "dec_time_mean_s", "dec_time_std_s",
                  "enc_mbps_mean", "enc_mbps_std", "dec_mbps_mean", "dec_mbps_std"]


def parse_size(label: str) -> int:
    m = re.fullmatch(r"(\d+)\s*(B|KB|MB)", label.strip().upper())
    if not m:
        raise ValueError(f"ukuran tidak valid: {label!r} (contoh: 1KB, 1MB, 50MB)")
    return int(m.group(1)) * {"B": 1, "KB": 1024, "MB": MB}[m.group(2)]


def _fmt(x: float) -> str:
    return f"{x:.9g}"


def _std(values: list[float]) -> float:
    return statistics.stdev(values) if len(values) > 1 else 0.0


def run_benchmark(algorithms, size_labels, reps, passphrase, kdf: KdfParams,
                  ascon_max_size: int | None = None, ascon_reps: int | None = None,
                  log=lambda msg: print(msg, file=sys.stderr, flush=True)):
    """Jalankan benchmark. Kembalikan (baris_mentah, baris_ringkasan, daftar_dilewati)."""
    raw, skipped = [], []
    for label in size_labels:
        size = parse_size(label)
        data = make_archive(size)
        expected = sha256_hex(data)
        for algo in algorithms:
            n_reps = reps
            if algo == "Ascon-AEAD128":
                if ascon_max_size is not None and size > ascon_max_size:
                    skipped.append((algo, label))
                    log(f"[lewati] {algo} {label}: melebihi --ascon-max-size")
                    continue
                n_reps = ascon_reps or reps
            spec = SPECS[algo]
            key = derive_key(passphrase, new_salt(), spec.key_len, kdf)
            aad = make_aad(algo)

            warm = data[:min(size, 65536)]
            w_nonce = new_nonce(algo)
            t0 = time.perf_counter()
            w_ct = encrypt(algo, key, w_nonce, warm, aad)
            w_time = time.perf_counter() - t0
            decrypt(algo, key, w_nonce, w_ct, aad)
            est = 2 * (size / max(len(warm), 1)) * w_time * n_reps
            log(f"[mulai ] {algo} {label} x{n_reps}  (perkiraan {est:.1f} detik)")

            for rep in range(1, n_reps + 1):
                nonce = new_nonce(algo)  # nonce baru tiap enkripsi
                gc.collect()
                t0 = time.perf_counter()
                ct = encrypt(algo, key, nonce, data, aad)
                t1 = time.perf_counter()
                pt = decrypt(algo, key, nonce, ct, aad)
                t2 = time.perf_counter()
                if sha256_hex(pt) != expected:
                    raise RuntimeError(f"{algo} {label} ulangan {rep}: hasil dekripsi != data asli")
                enc_t, dec_t = t1 - t0, t2 - t1
                raw.append({
                    "algorithm": algo, "size_label": label, "size_bytes": size, "rep": rep,
                    "enc_time_s": enc_t, "dec_time_s": dec_t,
                    "enc_mbps": (size / MB) / enc_t, "dec_mbps": (size / MB) / dec_t,
                    "verified": True,
                })
                del ct, pt
            log(f"[selesai] {algo} {label}")
    return raw, summarize(raw), skipped


def summarize(raw: list[dict]) -> list[dict]:
    groups: dict[tuple, list[dict]] = {}
    for row in raw:
        groups.setdefault((row["algorithm"], row["size_label"], row["size_bytes"]), []).append(row)
    out = []
    for (algo, label, size), rows in groups.items():
        def col(name):
            return [r[name] for r in rows]
        out.append({
            "algorithm": algo, "size_label": label, "size_bytes": size, "n": len(rows),
            "enc_time_mean_s": statistics.fmean(col("enc_time_s")), "enc_time_std_s": _std(col("enc_time_s")),
            "dec_time_mean_s": statistics.fmean(col("dec_time_s")), "dec_time_std_s": _std(col("dec_time_s")),
            "enc_mbps_mean": statistics.fmean(col("enc_mbps")), "enc_mbps_std": _std(col("enc_mbps")),
            "dec_mbps_mean": statistics.fmean(col("dec_mbps")), "dec_mbps_std": _std(col("dec_mbps")),
        })
    return out


def _write_csv(path: Path, fields: list[str], rows: list[dict]) -> None:
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            writer.writerow({k: (_fmt(v) if isinstance(v, float) else v) for k, v in row.items()})


def save_results(out_dir: Path, raw: list[dict], summary: list[dict]) -> tuple[Path, Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    raw_path = out_dir / "benchmark_raw.csv"
    summary_path = out_dir / "benchmark.csv"
    _write_csv(raw_path, RAW_FIELDS, raw)
    _write_csv(summary_path, SUMMARY_FIELDS, summary)
    return raw_path, summary_path


def load_summary(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))
