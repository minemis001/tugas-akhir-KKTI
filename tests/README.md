# Skenario Pengujian

Jalankan semua tes: `pytest -v` (simpan output ke `results/hasil_pytest.txt` dengan `pytest -v | tee results/hasil_pytest.txt`).

Untuk menyertakan Ascon pada data 50 MB di T1 (butuh beberapa menit karena Python murni): `KKTI_FULL_T1=1 pytest -v`.
Benchmark penuh (T5): `python src/main.py benchmark` (lihat README bagian Cara Penggunaan).

Hasil di bawah berasal dari perangkat penulis: **72 lulus, 1 dilewati** (`results/hasil_pytest.txt`). Tes memakai parameter Argon2id ringan (t=1, m=8 MiB, p=1) agar cepat; benchmark memakai t=3, m=64 MiB, p=4.

| ID | Skenario | Langkah / Input | Hasil yang diharapkan | Hasil aktual | Status | Bukti |
|---|---|---|---|---|---|---|
| T1 | Fungsi normal | Enkripsi lalu dekripsi data sintetis 1 KB, 1 MB, 50 MB dengan AES-256-GCM, ChaCha20-Poly1305, Ascon-AEAD128 (`test_t1_fungsi_normal`) | SHA-256 hasil dekripsi sama dengan SHA-256 data asli; panjang ciphertext = data + 16 byte tag | 8 dari 9 kasus lulus; Ascon-AEAD128 50 MB dilewati | Lulus (1 dilewati) | `results/hasil_pytest.txt` |
| T2 | Kunci/nonce salah | Dekripsi dengan passphrase salah, salt lain, nonce lain, dan AAD lain (`test_t2_*`) | `AuthenticationError`, tanpa crash dan tanpa data keluar | 12 dari 12 kasus ditolak dengan `AuthenticationError` | Lulus | `results/hasil_pytest.txt` |
| T3 | Manipulasi data (ubah 1 byte) | Balik 1 bit pada byte awal, tengah, akhir ciphertext, byte pertama dan terakhir tag; ciphertext dipotong (`test_t3_*`) untuk ketiga algoritma | Terdeteksi, `AuthenticationError` | 18 dari 18 kasus ditolak dengan `AuthenticationError` | Lulus | `results/hasil_pytest.txt` |
| T4 | Ancaman spesifik: RC4 tanpa integritas vs AEAD | Ubah 1 byte ciphertext RC4 lalu dekripsi; ubah byte yang sama pada ciphertext AEAD (`test_t4_rc4_tidak_mendeteksi_perubahan_tapi_aead_menolak`); nonce tidak berulang pada 2000 pembangkitan | RC4 mendekripsi tanpa error menjadi data rusak tepat 1 byte, hanya SHA-256 eksternal yang menandai; AEAD menolak | RC4 menerima 1 byte rusak tanpa error; ketiga AEAD menolak. Uji keunikan nonce dan ciphertext 6 dari 6 lulus | Lulus | `results/hasil_pytest.txt` |
| T5 | Kinerja | 3 ukuran data × 10 ulangan per algoritma (`python src/main.py benchmark --ascon-max-size 1MB`); `test_t5_*` menguji pipeline CSV secara cepat | Waktu rata-rata ± simpangan baku, throughput MB/s, CSV dan grafik terisi lengkap | AES-256-GCM dan ChaCha20-Poly1305: 3 ukuran × 10 ulangan. Ascon-AEAD128: 1 KB dan 1 MB × 10 ulangan; 50 MB tidak dijalankan. `test_t5_*` 2 dari 2 lulus | Lulus (Ascon 50 MB tidak diukur) | `results/benchmark.csv`, `results/benchmark_raw.csv`, `results/benchmark_throughput.png` |

Pengujian tambahan: `tests/test_ascon_kat.py` memverifikasi Ascon-AEAD128 terhadap vektor uji resmi (KAT) dari repositori ascon-c: 19 dari 1089 vektor cocok, dan vektor yang diubah ditolak.

**Lingkungan uji:** Intel Core Ultra 7 155H (22 core logis), RAM 15,7 GiB, Windows 11, Python 3.14.2, cryptography 51.0.1 (lihat `results/device_specs.txt`).
