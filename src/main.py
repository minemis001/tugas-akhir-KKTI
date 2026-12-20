"""Titik masuk aplikasi. Struktur perintah ini hanya contoh; sesuaikan dengan topik Anda.

Saran: pisahkan logika kriptografi (mis. src/crypto_core.py) dari antarmuka (CLI/GUI)
agar mudah diuji.
"""
import argparse


def main():
    parser = argparse.ArgumentParser(description="[Nama aplikasi]")
    sub = parser.add_subparsers(dest="perintah", required=True)

    p = sub.add_parser("contoh", help="Perintah contoh")
    p.add_argument("input")

    args = parser.parse_args()
    if args.perintah == "contoh":
        print(f"Memproses {args.input} ... (belum diimplementasikan)")


if __name__ == "__main__":
    main()
