"""Kerangka pengujian. Ganti isi setiap fungsi dengan pemanggilan kode Anda.

Pola uji negatif yang baik: pastikan operasi GAGAL dengan exception yang tepat
(mis. cryptography.exceptions.InvalidTag / InvalidSignature), bukan sekadar
"tidak crash". Hapus baris pytest.skip setelah tes diisi.
"""
import pytest


def test_t1_fungsi_normal(tmp_path):
    pytest.skip("Belum diisi: enkripsi/simpan/tanda tangani lalu cek hasilnya kembali sama")


def test_t2_kunci_salah(tmp_path):
    pytest.skip("Belum diisi: gunakan password/kunci lain, pastikan ditolak dengan pytest.raises(...)")


def test_t3_manipulasi_data(tmp_path):
    pytest.skip("Belum diisi: ubah 1 byte ciphertext/dokumen/signature, pastikan ditolak")
    # Contoh mengubah 1 byte:
    # data = bytearray(path.read_bytes()); data[-1] ^= 0x01; path.write_bytes(bytes(data))


def test_t4_ancaman_spesifik(tmp_path):
    pytest.skip("Belum diisi: sesuai threat model topik Anda")
