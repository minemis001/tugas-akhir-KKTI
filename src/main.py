"""CLI benchmark AEAD untuk arsip ekspor chat dan jurnal pribadi (data sintetis).

Contoh:
  python src/main.py benchmark                       # 3 ukuran x 10 ulangan, semua algoritma
  python src/main.py benchmark --sizes 1KB 1MB --reps 3 --out results/uji_cepat
  python src/main.py benchmark --ascon-max-size 1MB  # batasi Ascon (Python murni, lambat)
  python src/main.py plot                            # buat grafik dari results/benchmark.csv
  python src/main.py specs                           # tulis results/device_specs.txt
  python src/main.py gen-data --out results/tmp      # simpan data sintetis ke disk (opsional)
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import config  # noqa: E402
from benchmark import DEFAULT_SIZES, parse_size, run_benchmark, save_results  # noqa: E402
from crypto_core import ALGORITHMS  # noqa: E402
from datagen import write_samples  # noqa: E402
from plotting import plot_throughput  # noqa: E402
from specs import collect_specs  # noqa: E402


def _out_dir(value: str) -> Path:
    p = Path(value)
    return p if p.is_absolute() else config.ROOT / p


def cmd_benchmark(args) -> int:
    kdf = config.kdf_params_from_env()
    passphrase = config.get_passphrase()
    out = _out_dir(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "device_specs.txt").write_text(collect_specs(kdf), encoding="utf-8")

    ascon_max = parse_size(args.ascon_max_size) if args.ascon_max_size else None
    raw, summary, skipped = run_benchmark(args.algos, args.sizes, args.reps, passphrase, kdf,
                                          ascon_max_size=ascon_max, ascon_reps=args.ascon_reps)
    raw_path, summary_path = save_results(out, raw, summary)
    print(f"Hasil mentah  : {raw_path}")
    print(f"Ringkasan     : {summary_path}")
    print(f"Spesifikasi   : {out / 'device_specs.txt'}")
    if skipped:
        print("Dilewati      : " + ", ".join(f"{a} {s}" for a, s in skipped))
    if not args.no_plot:
        print(f"Grafik        : {plot_throughput(summary_path, out / 'benchmark_throughput.png')}")
    return 0


def cmd_plot(args) -> int:
    out = _out_dir(args.out)
    print(plot_throughput(out / "benchmark.csv", out / "benchmark_throughput.png"))
    return 0


def cmd_specs(args) -> int:
    out = _out_dir(args.out)
    out.mkdir(parents=True, exist_ok=True)
    path = out / "device_specs.txt"
    path.write_text(collect_specs(config.kdf_params_from_env()), encoding="utf-8")
    print(path)
    return 0


def cmd_gen_data(args) -> int:
    sizes = {label: parse_size(label) for label in args.sizes}
    for path in write_samples(_out_dir(args.out), sizes):
        print(path)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Benchmark AEAD (AES-256-GCM, ChaCha20-Poly1305, Ascon-AEAD128)")
    sub = parser.add_subparsers(dest="perintah", required=True)

    p = sub.add_parser("benchmark", help="Jalankan benchmark, simpan CSV, spesifikasi, dan grafik")
    p.add_argument("--sizes", nargs="+", default=DEFAULT_SIZES, help="contoh: 1KB 1MB 50MB")
    p.add_argument("--reps", type=int, default=10, help="jumlah ulangan per kombinasi (default 10)")
    p.add_argument("--algos", nargs="+", default=list(ALGORITHMS), choices=ALGORITHMS)
    p.add_argument("--ascon-max-size", help="lewati Ascon untuk ukuran di atas ini (contoh: 1MB)")
    p.add_argument("--ascon-reps", type=int, help="jumlah ulangan khusus Ascon (default sama dengan --reps)")
    p.add_argument("--out", default="results", help="folder keluaran (default results)")
    p.add_argument("--no-plot", action="store_true", help="jangan buat grafik")
    p.set_defaults(func=cmd_benchmark)

    p = sub.add_parser("plot", help="Buat grafik dari benchmark.csv")
    p.add_argument("--out", default="results")
    p.set_defaults(func=cmd_plot)

    p = sub.add_parser("specs", help="Tulis device_specs.txt")
    p.add_argument("--out", default="results")
    p.set_defaults(func=cmd_specs)

    p = sub.add_parser("gen-data", help="Simpan data sintetis ke disk")
    p.add_argument("--sizes", nargs="+", default=DEFAULT_SIZES)
    p.add_argument("--out", default="results/tmp")
    p.set_defaults(func=cmd_gen_data)
    return parser


def main() -> int:
    config.load_env()
    args = build_parser().parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
