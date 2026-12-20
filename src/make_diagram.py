"""Buat diagram arsitektur/alur data -> docs/arsitektur.png (jalankan: python src/make_diagram.py)."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "docs" / "arsitektur.png"

fig, ax = plt.subplots(figsize=(6.2, 7.6))
ax.set_xlim(-0.5, 10)
ax.set_ylim(0, 12.4)
ax.axis("off")


def box(cx, cy, w, h, text, fc="#e8f0fe", ec="#2b5fb3", fs=8.5):
    ax.add_patch(FancyBboxPatch((cx - w / 2, cy - h / 2), w, h, boxstyle="round,pad=0.05,rounding_size=0.15",
                                fc=fc, ec=ec, lw=1.2))
    ax.text(cx, cy, text, ha="center", va="center", fontsize=fs)
    return cx, cy, w, h


def arrow(p, q, style="-|>", ls="-", color="#333333", rad=0.0):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle=style, mutation_scale=11, lw=1.2, ls=ls, color=color,
                                 connectionstyle=f"arc3,rad={rad}"))


# baris 1: masukan
data = box(2.6, 11.5, 4.6, 1.1, "Synthetic data\n(chat export JSON,\njournal Markdown)", "#fff4e0", "#c77700")
pw = box(7.6, 11.5, 3.8, 1.1, "Passphrase\n(env / prompt,\nnever hard-coded)", "#fff4e0", "#c77700")
# baris 2
sha = box(2.0, 9.6, 3.4, 1.0, "SHA-256\n(hash of original data)", "#e6f4ea", "#2e7d32")
kdf = box(7.6, 9.6, 3.8, 1.0, "Argon2id + random\nsalt (16 B) -> key", "#e6f4ea", "#2e7d32")
# baris 3
enc = box(5.0, 7.5, 8.6, 1.5,
          "AEAD encryption + fresh random nonce + AAD\nAES-256-GCM | ChaCha20-Poly1305 | Ascon-AEAD128", "#e8f0fe", "#2b5fb3")
# baris 4
out = box(5.0, 5.5, 8.6, 1.1, "Ciphertext || 16-byte tag (+ salt, nonce)\n-> stored in cloud", "#f3e8fd", "#6a1b9a")
# baris 5
dec = box(5.0, 3.6, 8.6, 1.1, "AEAD decryption: verify tag first\n(reject on wrong key / nonce / 1-byte change)",
          "#fce8e6", "#c62828")
# baris 6
cmp_ = box(5.0, 1.7, 8.6, 1.0, "SHA-256(decrypted) == SHA-256(original) ?", "#e6f4ea", "#2e7d32")

arrow((2.0, 10.93), (2.0, 10.12))              # data -> sha
arrow((7.6, 10.93), (7.6, 10.12))              # pw -> kdf
arrow((7.6, 9.08), (7.6, 8.27))                # kdf -> enc
arrow((4.5, 10.93), (4.5, 8.27))               # data (plaintext) -> enc
arrow((5.0, 6.73), (5.0, 6.07))                # enc -> out
arrow((5.0, 4.93), (5.0, 4.17))                # out -> dec
arrow((5.0, 3.03), (5.0, 2.22))                # dec -> cmp
# hash asli dibawa ke pembanding (garis putus-putus di sisi kiri)
ax.plot([0.3, 0.0], [9.6, 9.6], ls="--", color="#2e7d32", lw=1.1)
ax.plot([0.0, 0.0], [9.6, 1.7], ls="--", color="#2e7d32", lw=1.1)
arrow((0.0, 1.7), (0.7, 1.7), ls="--", color="#2e7d32")
ax.text(-0.25, 5.6, "original hash", rotation=90, fontsize=7.5, color="#2e7d32", ha="center", va="center")
ax.text(4.75, 9.6, "plaintext", fontsize=7.5, color="#333333", ha="center", va="center", rotation=90)

fig.savefig(OUT, dpi=220, bbox_inches="tight", facecolor="white")
print(OUT)
