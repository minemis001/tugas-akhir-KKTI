"""Grafik batang throughput (rata-rata +- simpangan baku) dari results/benchmark.csv."""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from benchmark import load_summary  # noqa: E402


def plot_throughput(summary_csv: Path, out_png: Path) -> Path:
    rows = load_summary(summary_csv)
    if not rows:
        raise SystemExit(f"{summary_csv} kosong; jalankan benchmark dulu.")
    algos = list(dict.fromkeys(r["algorithm"] for r in rows))
    sizes = sorted({(int(r["size_bytes"]), r["size_label"]) for r in rows})
    lookup = {(r["algorithm"], r["size_label"]): r for r in rows}

    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8), sharey=True)
    width = 0.8 / len(algos)
    for ax, (key, title) in zip(axes, [("enc", "Encryption"), ("dec", "Decryption")]):
        for i, algo in enumerate(algos):
            xs, means, stds = [], [], []
            for j, (_, label) in enumerate(sizes):
                r = lookup.get((algo, label))
                if r is None:
                    continue
                xs.append(j + (i - (len(algos) - 1) / 2) * width)
                means.append(float(r[f"{key}_mbps_mean"]))
                stds.append(float(r[f"{key}_mbps_std"]))
            ax.bar(xs, means, width, yerr=stds, capsize=2, label=algo)
        ax.set_xticks(range(len(sizes)))
        ax.set_xticklabels([label for _, label in sizes])
        ax.set_yscale("log")
        ax.set_xlabel("Data size")
        ax.set_title(f"{title} throughput")
        ax.grid(axis="y", alpha=0.3)
    axes[0].set_ylabel("Throughput (MB/s, log scale)")
    axes[1].legend(fontsize=8)
    fig.tight_layout()
    out_png.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_png, dpi=200)
    plt.close(fig)
    return out_png
