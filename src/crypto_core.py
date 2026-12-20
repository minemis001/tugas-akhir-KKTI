"""Inti kriptografi: KDF Argon2id, tiga AEAD, SHA-256, dan RC4 (hanya pembanding uji T4).

Semua primitif memakai pustaka tepercaya:
  - AES-256-GCM dan ChaCha20-Poly1305 : paket `cryptography` (OpenSSL, kode C)
  - Ascon-AEAD128                     : implementasi referensi Python murni (src/vendor/ascon.py)
  - Argon2id                          : paket `argon2-cffi`
  - SHA-256                           : hashlib

Aturan yang dijaga modul ini:
  - kunci tidak pernah ditulis di kode; kunci diturunkan dari passphrase + salt acak;
  - nonce HARUS baru untuk setiap enkripsi (new_nonce memakai os.urandom);
  - kegagalan autentikasi selalu menjadi AuthenticationError (bukan hasil diam-diam).
"""
from __future__ import annotations

import hashlib
import importlib.util
import os
from dataclasses import dataclass
from pathlib import Path

from argon2.low_level import Type, hash_secret_raw
from cryptography.exceptions import InvalidTag
from cryptography.hazmat.decrepit.ciphers.algorithms import ARC4
from cryptography.hazmat.primitives.ciphers import Cipher
from cryptography.hazmat.primitives.ciphers.aead import AESGCM, ChaCha20Poly1305

from config import KdfParams

SALT_LEN = 16
TAG_LEN = 16


class AuthenticationError(Exception):
    """Tag autentikasi tidak cocok: kunci/nonce/AAD salah atau data diubah."""


@dataclass(frozen=True)
class AeadSpec:
    name: str
    key_len: int    # byte
    nonce_len: int  # byte
    tag_len: int = TAG_LEN


SPECS: dict[str, AeadSpec] = {
    "AES-256-GCM": AeadSpec("AES-256-GCM", key_len=32, nonce_len=12),
    "ChaCha20-Poly1305": AeadSpec("ChaCha20-Poly1305", key_len=32, nonce_len=12),
    "Ascon-AEAD128": AeadSpec("Ascon-AEAD128", key_len=16, nonce_len=16),
}
ALGORITHMS = tuple(SPECS)

_ASCON = None


def _ascon_module():
    """Muat implementasi Ascon-AEAD128 dari src/vendor/ascon.py (sekali saja)."""
    global _ASCON
    if _ASCON is None:
        path = Path(__file__).resolve().parent / "vendor" / "ascon.py"
        spec = importlib.util.spec_from_file_location("kkti_vendor_ascon", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        _ASCON = module
    return _ASCON


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def new_salt() -> bytes:
    return os.urandom(SALT_LEN)


def new_nonce(algorithm: str) -> bytes:
    """Nonce acak baru. Panggil untuk SETIAP enkripsi."""
    return os.urandom(SPECS[algorithm].nonce_len)


def make_aad(algorithm: str) -> bytes:
    """AAD: mengikat ciphertext ke nama algoritma (tidak rahasia, ikut diautentikasi)."""
    return f"kkti-aead-benchmark/v1|{algorithm}".encode("ascii")


def derive_key(passphrase: str | bytes, salt: bytes, length: int = 32,
               params: KdfParams | None = None) -> bytes:
    """Turunkan kunci dengan Argon2id (RFC 9106) dari passphrase dan salt."""
    params = params or KdfParams()
    if len(salt) < 8:
        raise ValueError("salt minimal 8 byte (disarankan 16 byte)")
    secret = passphrase.encode("utf-8") if isinstance(passphrase, str) else passphrase
    return hash_secret_raw(
        secret=secret,
        salt=salt,
        time_cost=params.time_cost,
        memory_cost=params.memory_cost_kib,
        parallelism=params.parallelism,
        hash_len=length,
        type=Type.ID,
    )


def _check_sizes(algorithm: str, key: bytes, nonce: bytes) -> AeadSpec:
    if algorithm not in SPECS:
        raise ValueError(f"algoritma tidak dikenal: {algorithm}")
    spec = SPECS[algorithm]
    if len(key) != spec.key_len:
        raise ValueError(f"{algorithm}: kunci harus {spec.key_len} byte, bukan {len(key)}")
    if len(nonce) != spec.nonce_len:
        raise ValueError(f"{algorithm}: nonce harus {spec.nonce_len} byte, bukan {len(nonce)}")
    return spec


def encrypt(algorithm: str, key: bytes, nonce: bytes, plaintext: bytes, aad: bytes = b"") -> bytes:
    """Kembalikan ciphertext || tag (tag 16 byte di akhir)."""
    _check_sizes(algorithm, key, nonce)
    if algorithm == "AES-256-GCM":
        return AESGCM(key).encrypt(nonce, plaintext, aad)
    if algorithm == "ChaCha20-Poly1305":
        return ChaCha20Poly1305(key).encrypt(nonce, plaintext, aad)
    return _ascon_module().ascon_encrypt(key, nonce, aad, plaintext, "Ascon-AEAD128")


def decrypt(algorithm: str, key: bytes, nonce: bytes, data: bytes, aad: bytes = b"") -> bytes:
    """Dekripsi ciphertext || tag. Lempar AuthenticationError jika autentikasi gagal."""
    _check_sizes(algorithm, key, nonce)
    if len(data) < TAG_LEN:
        raise AuthenticationError("data lebih pendek dari tag autentikasi")
    if algorithm == "Ascon-AEAD128":
        result = _ascon_module().ascon_decrypt(key, nonce, aad, data, "Ascon-AEAD128")
        if result is None:  # pustaka Ascon mengembalikan None saat tag salah
            raise AuthenticationError(f"{algorithm}: tag autentikasi tidak cocok")
        return result
    cipher = AESGCM(key) if algorithm == "AES-256-GCM" else ChaCha20Poly1305(key)
    try:
        return cipher.decrypt(nonce, data, aad)
    except InvalidTag as exc:
        raise AuthenticationError(f"{algorithm}: tag autentikasi tidak cocok") from exc


def rc4_crypt(key: bytes, data: bytes) -> bytes:
    """RC4 (simetris: enkripsi = dekripsi). HANYA untuk uji T4 sebagai pembanding historis.

    RC4 tidak punya tag autentikasi dan sudah dinyatakan tidak aman (RFC 7465).
    Jangan dipakai untuk melindungi data.
    """
    return Cipher(ARC4(key), mode=None).encryptor().update(data)
