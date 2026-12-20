"""Verifikasi Ascon-AEAD128 (src/vendor/ascon.py) terhadap vektor uji resmi (KAT) dari ascon-c."""
from pathlib import Path

import pytest

from crypto_core import AuthenticationError, decrypt, encrypt

KAT = Path(__file__).resolve().parent / "data" / "ascon_aead128_kat_subset.txt"


def _load():
    vectors, cur = [], {}
    for line in KAT.read_text(encoding="utf-8").splitlines():
        if line.startswith("#"):
            continue
        if not line.strip():
            if cur:
                vectors.append(cur)
                cur = {}
            continue
        k, v = (x.strip() for x in line.split("=", 1))
        cur[k] = v
    if cur:
        vectors.append(cur)
    return vectors


VECTORS = _load()


def test_kat_tersedia():
    assert len(VECTORS) >= 10


@pytest.mark.parametrize("vec", VECTORS, ids=lambda v: f"count{v['Count']}")
def test_ascon_aead128_cocok_dengan_vektor_resmi(vec):
    key, nonce, pt, ad, ct = (bytes.fromhex(vec[k]) for k in ("Key", "Nonce", "PT", "AD", "CT"))
    assert encrypt("Ascon-AEAD128", key, nonce, pt, ad) == ct
    assert decrypt("Ascon-AEAD128", key, nonce, ct, ad) == pt


def test_ascon_kat_diubah_ditolak():
    vec = VECTORS[-1]
    key, nonce, ad, ct = (bytes.fromhex(vec[k]) for k in ("Key", "Nonce", "AD", "CT"))
    bad = bytearray(ct)
    bad[0] ^= 1
    with pytest.raises(AuthenticationError):
        decrypt("Ascon-AEAD128", key, nonce, bytes(bad), ad)
