"""Pengujian T1-T5 untuk benchmark AEAD (AES-256-GCM, ChaCha20-Poly1305, Ascon-AEAD128).

T1 fungsi normal | T2 kunci/nonce salah | T3 manipulasi 1 byte | T4 RC4 vs AEAD | T5 kinerja (smoke)
Semua data sintetis. Uji negatif memastikan GAGAL dengan AuthenticationError yang tepat.
"""
import csv
import os

import pytest

from benchmark import SUMMARY_FIELDS, parse_size, run_benchmark, save_results
from crypto_core import (ALGORITHMS, SPECS, AuthenticationError, decrypt, derive_key, encrypt,
                         make_aad, new_nonce, new_salt, rc4_crypt, sha256_hex)
from datagen import make_archive, make_chat_export, make_journal

ALGOS = list(ALGORITHMS)


def _setup(algo, passphrase, kdf):
    key = derive_key(passphrase, new_salt(), SPECS[algo].key_len, kdf)
    return key, new_nonce(algo), make_aad(algo)


# ---------------------------------------------------------------- T1 fungsi normal
@pytest.mark.parametrize("algo", ALGOS)
@pytest.mark.parametrize("size_label", ["1KB", "1MB", "50MB"])
def test_t1_fungsi_normal(algo, size_label, passphrase, kdf, full_t1):
    if size_label == "50MB" and algo == "Ascon-AEAD128" and not full_t1:
        pytest.skip("Ascon Python murni 50 MB sangat lambat; set KKTI_FULL_T1=1 untuk menjalankannya")
    data = make_archive(parse_size(size_label))
    key, nonce, aad = _setup(algo, passphrase, kdf)
    ct = encrypt(algo, key, nonce, data, aad)
    assert len(ct) == len(data) + SPECS[algo].tag_len
    assert ct[:-16] != data
    assert sha256_hex(decrypt(algo, key, nonce, ct, aad)) == sha256_hex(data)


# ---------------------------------------------------------------- T2 kunci / nonce salah
@pytest.mark.parametrize("algo", ALGOS)
def test_t2_passphrase_salah(algo, passphrase, kdf):
    data = make_archive(4096)
    salt, nonce, aad = new_salt(), new_nonce(algo), make_aad(algo)
    key = derive_key(passphrase, salt, SPECS[algo].key_len, kdf)
    ct = encrypt(algo, key, nonce, data, aad)
    wrong = derive_key(passphrase + "x", salt, SPECS[algo].key_len, kdf)
    with pytest.raises(AuthenticationError):
        decrypt(algo, wrong, nonce, ct, aad)


@pytest.mark.parametrize("algo", ALGOS)
def test_t2_salt_salah(algo, passphrase, kdf):
    data = make_archive(4096)
    nonce, aad = new_nonce(algo), make_aad(algo)
    key = derive_key(passphrase, new_salt(), SPECS[algo].key_len, kdf)
    ct = encrypt(algo, key, nonce, data, aad)
    wrong = derive_key(passphrase, new_salt(), SPECS[algo].key_len, kdf)  # salt lain
    with pytest.raises(AuthenticationError):
        decrypt(algo, wrong, nonce, ct, aad)


@pytest.mark.parametrize("algo", ALGOS)
def test_t2_nonce_salah(algo, passphrase, kdf):
    data = make_archive(4096)
    key, nonce, aad = _setup(algo, passphrase, kdf)
    ct = encrypt(algo, key, nonce, data, aad)
    other = new_nonce(algo)
    assert other != nonce
    with pytest.raises(AuthenticationError):
        decrypt(algo, key, other, ct, aad)


@pytest.mark.parametrize("algo", ALGOS)
def test_t2_aad_salah(algo, passphrase, kdf):
    data = make_archive(4096)
    key, nonce, aad = _setup(algo, passphrase, kdf)
    ct = encrypt(algo, key, nonce, data, aad)
    with pytest.raises(AuthenticationError):
        decrypt(algo, key, nonce, ct, aad + b"x")


# ---------------------------------------------------------------- T3 manipulasi 1 byte
def _flip(blob: bytes, index: int) -> bytes:
    arr = bytearray(blob)
    arr[index] ^= 0x01
    return bytes(arr)


@pytest.mark.parametrize("algo", ALGOS)
@pytest.mark.parametrize("where", ["awal", "tengah", "akhir_ciphertext", "tag_pertama", "tag_terakhir"])
def test_t3_ubah_satu_byte(algo, where, passphrase, kdf):
    data = make_archive(4096)
    key, nonce, aad = _setup(algo, passphrase, kdf)
    ct = encrypt(algo, key, nonce, data, aad)
    body = len(ct) - SPECS[algo].tag_len
    index = {"awal": 0, "tengah": body // 2, "akhir_ciphertext": body - 1,
             "tag_pertama": body, "tag_terakhir": len(ct) - 1}[where]
    with pytest.raises(AuthenticationError):
        decrypt(algo, key, nonce, _flip(ct, index), aad)


@pytest.mark.parametrize("algo", ALGOS)
def test_t3_ciphertext_dipotong(algo, passphrase, kdf):
    key, nonce, aad = _setup(algo, passphrase, kdf)
    ct = encrypt(algo, key, nonce, make_archive(4096), aad)
    with pytest.raises(AuthenticationError):
        decrypt(algo, key, nonce, ct[:-1], aad)
    with pytest.raises(AuthenticationError):
        decrypt(algo, key, nonce, b"\x00" * 5, aad)


# ---------------------------------------------------------------- T4 RC4 tanpa integritas vs AEAD
def test_t4_rc4_tidak_mendeteksi_perubahan_tapi_aead_menolak(passphrase, kdf):
    data = make_archive(4096)
    original_hash = sha256_hex(data)

    rc4_key = derive_key(passphrase, new_salt(), 16, kdf)
    rc4_ct = rc4_crypt(rc4_key, data)
    assert rc4_crypt(rc4_key, rc4_ct) == data  # tanpa gangguan: RC4 bekerja normal

    tampered = _flip(rc4_ct, 100)
    result = rc4_crypt(rc4_key, tampered)  # RC4: TIDAK ada error / peringatan
    assert result != data
    assert sha256_hex(result) != original_hash  # rusak, dan hanya hash eksternal yang bisa menandainya
    diff = [i for i in range(len(data)) if data[i] != result[i]]
    assert diff == [100]  # kerusakan terprediksi persis 1 byte (malleability aliran)

    for algo in ALGOS:  # AEAD: perubahan yang sama langsung ditolak
        key, nonce, aad = _setup(algo, passphrase, kdf)
        ct = encrypt(algo, key, nonce, data, aad)
        with pytest.raises(AuthenticationError):
            decrypt(algo, key, nonce, _flip(ct, 100), aad)


@pytest.mark.parametrize("algo", ALGOS)
def test_t4_nonce_acak_tidak_berulang(algo):
    nonces = {new_nonce(algo) for _ in range(2000)}
    assert len(nonces) == 2000


@pytest.mark.parametrize("algo", ALGOS)
def test_t4_enkripsi_ulang_menghasilkan_ciphertext_berbeda(algo, passphrase, kdf):
    key, _, aad = _setup(algo, passphrase, kdf)
    data = make_archive(2048)
    assert encrypt(algo, key, new_nonce(algo), data, aad) != encrypt(algo, key, new_nonce(algo), data, aad)


# ---------------------------------------------------------------- T5 kinerja (smoke test pipeline)
def test_t5_benchmark_menghasilkan_csv_lengkap(tmp_path, passphrase, kdf):
    raw, summary, skipped = run_benchmark(ALGOS, ["1KB", "64KB"], 3, passphrase, kdf, log=lambda m: None)
    raw_path, summary_path = save_results(tmp_path, raw, summary)
    assert len(raw) == len(ALGOS) * 2 * 3 and not skipped
    assert all(r["verified"] for r in raw)
    with summary_path.open(newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    assert list(rows[0].keys()) == SUMMARY_FIELDS
    assert len(rows) == len(ALGOS) * 2 and all(int(r["n"]) == 3 for r in rows)
    assert raw_path.exists()


def test_t5_ascon_dibatasi_ukuran(passphrase, kdf):
    _, summary, skipped = run_benchmark(ALGOS, ["1KB", "64KB"], 2, passphrase, kdf,
                                        ascon_max_size=1024, log=lambda m: None)
    assert skipped == [("Ascon-AEAD128", "64KB")]
    assert not any(r["algorithm"] == "Ascon-AEAD128" and r["size_label"] == "64KB" for r in summary)


# ---------------------------------------------------------------- data sintetis & hygiene
@pytest.mark.parametrize("size", [1, 1024, 1_000_003])
def test_datagen_ukuran_tepat_dan_deterministik(size):
    assert len(make_archive(size)) == size
    assert make_archive(size) == make_archive(size)
    assert len(make_chat_export(size)) == size and len(make_journal(size)) == size


def test_tidak_ada_passphrase_hardcoded():
    """Tolak string literal yang diisikan ke nama passphrase/password, dan mode ECB, di src/."""
    import ast
    from pathlib import Path

    def rahasia(nama):
        nama = (nama or "").lower()
        return ("passphrase" in nama or "password" in nama) and "placeholder" not in nama

    def teks(node):
        return isinstance(node, ast.Constant) and isinstance(node.value, (str, bytes)) and bool(node.value)

    src = Path(__file__).resolve().parent.parent / "src"
    for path in src.glob("*.py"):
        text = path.read_text(encoding="utf-8")
        assert "ECB" not in text, f"mode ECB terdeteksi di {path.name}"
        for node in ast.walk(ast.parse(text)):
            pasangan = []
            if isinstance(node, (ast.Assign, ast.AnnAssign)):
                targets = node.targets if isinstance(node, ast.Assign) else [node.target]
                pasangan = [(getattr(t, "id", getattr(t, "attr", "")), node.value) for t in targets]
            elif isinstance(node, ast.keyword):
                pasangan = [(node.arg, node.value)]
            elif isinstance(node, ast.Call) and node.args:
                if getattr(node.func, "id", getattr(node.func, "attr", "")) == "derive_key":
                    pasangan = [("passphrase", node.args[0])]
            for nama, nilai in pasangan:
                assert not (rahasia(nama) and teks(nilai)), f"passphrase hardcoded di {path.name}:{nilai.lineno}"
