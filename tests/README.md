# Skenario Pengujian

Jalankan semua tes: `pytest -v` (simpan output ke `results/hasil_pytest.txt` dengan `pytest -v | tee results/hasil_pytest.txt`).

Untuk menyertakan Ascon pada data 50 MB di T1 (sekitar 5 menit pada Python murni): `KKTI_FULL_T1=1 pytest -v`.
Benchmark penuh (T5): `python src/main.py benchmark` (lihat README bagian Cara Penggunaan).

Kolom "Hasil aktual", "Status", dan "Bukti" diisi dari hasil menjalankan tes di perangkat Anda sendiri.

| ID | Skenario | Langkah / Input | Hasil yang diharapkan | Hasil aktual | Status | Bukti |
|---|---|---|---|---|---|---|
| T1 | Fungsi normal | Enkripsi lalu dekripsi data sintetis 1 KB, 1 MB, 50 MB dengan AES-256-GCM, ChaCha20-Poly1305, Ascon-AEAD128 (`test_t1_fungsi_normal`) | SHA-256 hasil dekripsi sama dengan SHA-256 data asli; panjang ciphertext = data + 16 byte tag | | | `results/hasil_pytest.txt` |
| T2 | Kunci/nonce salah | Dekripsi dengan passphrase salah, salt lain, nonce lain, dan AAD lain (`test_t2_*`) | `AuthenticationError`, tanpa crash dan tanpa data keluar | | | `results/hasil_pytest.txt` |
| T3 | Manipulasi data (ubah 1 byte) | Balik 1 bit pada byte awal, tengah, akhir ciphertext, byte pertama dan terakhir tag; ciphertext dipotong (`test_t3_*`) untuk ketiga algoritma | Terdeteksi, `AuthenticationError` | | | `results/hasil_pytest.txt` |
| T4 | Ancaman spesifik: RC4 tanpa integritas vs AEAD | Ubah 1 byte ciphertext RC4 lalu dekripsi; ubah byte yang sama pada ciphertext AEAD (`test_t4_rc4_tidak_mendeteksi_perubahan_tapi_aead_menolak`); nonce tidak berulang pada 2000 pembangkitan | RC4 mendekripsi tanpa error menjadi data rusak tepat 1 byte, hanya SHA-256 eksternal yang menandai; AEAD menolak | | | `results/hasil_pytest.txt` |
| T5 | Kinerja | 3 ukuran data × 10 ulangan per algoritma (`python src/main.py benchmark`); `test_t5_*` menguji pipeline CSV secara cepat | Waktu rata-rata ± simpangan baku, throughput MB/s, CSV dan grafik terisi lengkap | | | `results/benchmark.csv`, `results/benchmark_raw.csv`, `results/benchmark_throughput.png` |

Pengujian tambahan: `tests/test_ascon_kat.py` memverifikasi Ascon-AEAD128 terhadap vektor uji resmi (KAT) dari repositori ascon-c.

**Lingkungan uji:** lihat `results/device_specs.txt` (dibuat otomatis oleh benchmark): CPU [...], RAM [...], OS [...], Python [...], cryptography [...]
