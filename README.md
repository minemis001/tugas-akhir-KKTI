# Analisis Kinerja AES-256-GCM, ChaCha20-Poly1305, dan Ascon-AEAD128 untuk Pengamanan Arsip Ekspor Chat dan Jurnal Pribadi

> Final Project Kriptografi dan Keamanan Teknologi Informasi, Universitas Mataram
> **Nama:** Ahmad Yadan Ulya Munaji · **NIM:** F1D02410100 · **Topik:** 3: Analisis Kinerja Algoritma Enkripsi Terautentikasi (AEAD), tingkat Standar · **Kelas:** C · **Branch:** `F1D02410100` · **Tag final:** `F1D02410100-v1.0`

## 1. Latar Belakang dan Tujuan
Ekspor riwayat chat dan catatan jurnal pribadi sering disimpan di penyimpanan awan sebagai cadangan. Jika akun atau penyedia layanan bocor, isi arsip dapat terbaca, dan arsip yang diubah pihak ketiga tidak terdeteksi. Enkripsi terautentikasi (AEAD) memberi kerahasiaan sekaligus deteksi perubahan, tetapi pilihan algoritmanya memengaruhi kecepatan.

Proyek ini membandingkan tiga AEAD (AES-256-GCM, ChaCha20-Poly1305, Ascon-AEAD128) pada data sintetis berukuran 1 KB, 1 MB, dan 50 MB dengan kunci yang diturunkan dari passphrase memakai Argon2id. Yang diukur: waktu enkripsi, waktu dekripsi, dan throughput (MB/s), disertai pengujian bahwa kunci salah dan data yang diubah selalu ditolak. Seluruh data adalah data sintetis; tidak ada chat atau jurnal asli di repositori ini.

## 2. Fitur
- [x] Penurunan kunci Argon2id dari passphrase dengan salt acak 16 byte
- [x] Enkripsi/dekripsi AES-256-GCM, ChaCha20-Poly1305, Ascon-AEAD128 dengan nonce acak baru di setiap enkripsi
- [x] Verifikasi SHA-256 data asli terhadap hasil dekripsi pada setiap ulangan benchmark
- [x] Generator data sintetis (ekspor chat JSON dan jurnal Markdown), ukuran tepat dan reprodusibel
- [x] Benchmark 3 ukuran × 10 ulangan, rata-rata ± simpangan baku, hasil mentah dan ringkasan CSV
- [x] Grafik throughput dan pencatatan spesifikasi perangkat otomatis
- [x] RC4 hanya sebagai pembanding historis pada uji T4 (bukan untuk melindungi data)

## 3. Threat Model
| Aset | Ancaman | Mekanisme penangkal |
|---|---|---|
| Isi arsip ekspor chat dan jurnal | Kebocoran data di penyimpanan awan (cloud breach) | Enkripsi AEAD sebelum diunggah: AES-256-GCM / ChaCha20-Poly1305 / Ascon-AEAD128 |
| Keutuhan arsip | Modifikasi arsip tanpa izin (tampering) | Tag autentikasi AEAD 16 byte (perubahan 1 byte ditolak), AAD, dan SHA-256 data asli |
| Passphrase / kunci | Tebak passphrase offline (brute-force) | Argon2id (memory-hard, t=3, m=64 MiB, p=4), salt acak 16 byte |
| Keunikan enkripsi | Nonce berulang dengan kunci yang sama | Nonce acak baru dari `os.urandom` untuk setiap enkripsi |

**Di luar cakupan:** malware/keylogger di perangkat pengguna, passphrase yang lemah atau bocor dari sisi pengguna, analisis lalu lintas dan metadata (nama file, ukuran), serangan kanal samping, serta penyimpanan kunci jangka panjang.

## 4. Algoritma dan Parameter
| Kebutuhan | Algoritma | Parameter | Alasan pemilihan |
|---|---|---|---|
| Kerahasiaan + integritas | AES-256-GCM (NIST SP 800-38D) | kunci 256 bit, nonce 96 bit acak, tag 128 bit | Standar de facto; dipercepat perangkat keras (AES-NI) pada banyak CPU |
| Kerahasiaan + integritas | ChaCha20-Poly1305 (RFC 8439) | kunci 256 bit, nonce 96 bit acak, tag 128 bit | Cepat tanpa perangkat keras khusus; pembanding utama AES-GCM |
| Kerahasiaan + integritas | Ascon-AEAD128 (NIST SP 800-232) | kunci 128 bit, nonce 128 bit acak, tag 128 bit | Standar enkripsi ringan NIST untuk perangkat terbatas |
| Penurunan kunci | Argon2id (RFC 9106) | t=3, m=65536 KiB, p=4, salt 16 byte, panjang keluaran sesuai algoritma (32 atau 16 byte) | Memory-hard, tahan brute-force GPU |
| Integritas data asli | SHA-256 | digest 256 bit | Memastikan hasil dekripsi sama persis dengan data asli |
| Pembanding historis (hanya T4) | RC4 | kunci 128 bit | Menunjukkan bahaya enkripsi tanpa autentikasi (RFC 7465) |

**AAD:** setiap enkripsi mengikat ciphertext ke string `kkti-aead-benchmark/v1|<nama algoritma>`.

**Manajemen kunci:** kunci tidak disimpan dan tidak ditulis di kode. Kunci diturunkan dari passphrase (variabel `BENCHMARK_PASSPHRASE` di `.env`, atau diketik saat diminta) dan salt acak 16 byte. Salt dan nonce tidak rahasia dan disimpan bersama ciphertext; yang rahasia hanya passphrase dan kunci turunannya.

**Implementasi Ascon:** paket `ascon` di PyPI (0.0.9) masih Ascon v1.2 dan tidak punya varian Ascon-AEAD128, sehingga repositori ini memakai `src/vendor/ascon.py` dari proyek pyascon (CC0). Kecocokannya dengan vektor uji resmi diperiksa di `tests/test_ascon_kat.py`.

## 5. Arsitektur
![Diagram arsitektur](docs/arsitektur.png)

Alur data: data sintetis dihitung SHA-256-nya, lalu dienkripsi dengan salah satu AEAD memakai kunci hasil Argon2id (passphrase + salt) dan nonce acak baru. Keluarannya adalah ciphertext dengan tag. Saat dekripsi, tag diperiksa lebih dulu; jika cocok, SHA-256 hasil dekripsi dibandingkan dengan SHA-256 data asli.

Struktur kode: `src/crypto_core.py` (KDF, AEAD, SHA-256, RC4), `src/datagen.py` (data sintetis), `src/benchmark.py` (pengukuran dan CSV), `src/plotting.py` (grafik), `src/specs.py` (spesifikasi perangkat), `src/main.py` (CLI), `src/make_diagram.py` (diagram).

## 6. Prasyarat
- Python 3.11+ (diuji dengan Python 3.14.2)
- OS yang telah diuji: Windows 11

## 7. Instalasi
```bash
git clone https://github.com/unram-if/kkti26-c.git
cd kkti26-c
git switch F1D02410100         # atau: git checkout F1D02410100-v1.0
python -m venv .venv
source .venv/bin/activate      # Windows PowerShell: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## 8. Konfigurasi
Salin `.env.example` menjadi `.env`, lalu ubah `BENCHMARK_PASSPHRASE` dengan passphrase uji Anda sendiri (benchmark menolak nilai placeholder). Jika tidak ada `.env`, passphrase ditanyakan saat program dijalankan.

| Variabel | Arti | Default |
|---|---|---|
| `BENCHMARK_PASSPHRASE` | Passphrase untuk Argon2id | (wajib) |
| `ARGON2_TIME_COST` | Jumlah iterasi Argon2id | 3 |
| `ARGON2_MEMORY_COST_KIB` | Memori Argon2id (KiB) | 65536 |
| `ARGON2_PARALLELISM` | Paralelisme Argon2id | 4 |

## 9. Cara Penggunaan
```bash
# Benchmark penuh: 1 KB, 1 MB, 50 MB x 10 ulangan, semua algoritma.
# Menulis results/benchmark_raw.csv, results/benchmark.csv, results/device_specs.txt, results/benchmark_throughput.png
python src/main.py benchmark

# Uji cepat (ukuran kecil, 3 ulangan) ke folder terpisah
python src/main.py benchmark --sizes 1KB 1MB --reps 3 --out results/uji_cepat

# Batasi Ascon (Python murni, lambat) pada ukuran besar atau kurangi ulangannya
python src/main.py benchmark --ascon-max-size 1MB
python src/main.py benchmark --ascon-reps 3

# Buat ulang grafik, tulis spesifikasi perangkat, simpan data sintetis ke disk
python src/main.py plot
python src/main.py specs
python src/main.py gen-data --out results/tmp
```
Satuan: 1 KB = 1024 byte, 1 MB = 2^20 byte; throughput (MB/s) = ukuran dalam MB dibagi waktu dalam detik. Waktu Argon2id tidak ikut dihitung dalam waktu enkripsi/dekripsi; kunci diturunkan sekali sebelum pengukuran.

Kolom `benchmark.csv`: `algorithm, size_label, size_bytes, n, enc_time_mean_s, enc_time_std_s, dec_time_mean_s, dec_time_std_s, enc_mbps_mean, enc_mbps_std, dec_mbps_mean, dec_mbps_std`. Hasil mentah per ulangan ada di `benchmark_raw.csv`.

## 10. Pengujian
```bash
pytest -v | tee results/hasil_pytest.txt
```
Ringkasan hasil (detail di [`tests/README.md`](tests/README.md), bukti di `results/`):

| No | Skenario | Status |
|---|---|---|
| 1 | Fungsi normal | Lulus 8/9 kasus; Ascon-AEAD128 50 MB dilewati |
| 2 | Kunci/kredensial salah | Lulus, 12/12 ditolak |
| 3 | Manipulasi data | Lulus, 18/18 ditolak |
| 4 | Ancaman spesifik: RC4 tanpa integritas vs AEAD | Lulus: RC4 menerima data rusak, AEAD menolak |
| 5 | Kinerja | Lulus; Ascon-AEAD128 50 MB tidak diukur |

**Hasil benchmark** (throughput MB/s, rata-rata ± simpangan baku, 10 ulangan):

| Algoritma | Ukuran | Enkripsi | Dekripsi |
|---|---|---|---|
| AES-256-GCM | 1 KB | 23,8 ± 2,6 | 142,4 ± 20,1 |
| AES-256-GCM | 1 MB | 2105 ± 106 | 2382 ± 116 |
| AES-256-GCM | 50 MB | 1920 ± 340 | 1834 ± 245 |
| ChaCha20-Poly1305 | 1 KB | 23,3 ± 1,5 | 139,7 ± 13,8 |
| ChaCha20-Poly1305 | 1 MB | 1246 ± 158 | 1379 ± 100 |
| ChaCha20-Poly1305 | 50 MB | 1112 ± 115 | 1144 ± 93 |
| Ascon-AEAD128 | 1 KB | 0,42 ± 0,05 | 0,41 ± 0,07 |
| Ascon-AEAD128 | 1 MB | 0,23 ± 0,07 | 0,22 ± 0,06 |

Perintah yang dipakai: `python src/main.py benchmark --ascon-max-size 1MB`. Ascon-AEAD128 50 MB dilewati karena percobaannya tidak selesai setelah lebih dari 3 jam. Waktu enkripsi Ascon 1 MB naik dari 2,9 detik (ulangan 1) menjadi 5,8 detik (ulangan 8); penyebabnya belum diverifikasi.

**Lingkungan uji:** lihat `results/device_specs.txt` (CPU, RAM, OS, versi Python, versi pustaka).

## 11. Keterbatasan
- Implementasi Ascon-AEAD128 di Python ditulis dalam Python murni, sedangkan AES-256-GCM dan ChaCha20-Poly1305 memakai OpenSSL (kode C, dengan percepatan perangkat keras bila ada). Selisih kecepatan yang besar mencerminkan perbedaan implementasi, bukan membuktikan bahwa algoritma Ascon lambat. Ascon dirancang untuk perangkat terbatas.
- Hasil kinerja hanya berlaku untuk perangkat, versi pustaka, dan beban sistem saat pengukuran. Pengukuran 1 KB berlangsung sangat singkat (mikrodetik) sehingga relatif lebih berfluktuasi.
- Data uji sintetis berbentuk teks; data nyata (misalnya lampiran media yang sudah terkompresi) tidak diuji. Enkripsi tidak bergantung pada isi data, tetapi tidak ada klaim untuk data lain.
- Kunci dan data tidak dihapus dari memori setelah dipakai (batasan umum Python).
- Keamanan sepenuhnya bergantung pada kekuatan passphrase pengguna. Metadata seperti ukuran arsip tidak disembunyikan.
- Format file arsip terenkripsi (header, penyimpanan salt dan nonce ke berkas) belum dibuat; proyek ini berfokus pada benchmark dan pengujian primitif.
- Ascon-AEAD128 mengikuti implementasi referensi pyascon (mengacu ke draf NIST SP 800-232) dan cocok dengan 19 dari 1089 vektor uji resmi ascon-c yang diuji.

## 12. Pernyataan Penggunaan AI
Saya menggunakan **Claude (Anthropic)** untuk menyusun kerangka kode (`src/`), pengujian (`tests/`), diagram arsitektur, dan draf README, serta untuk memeriksa kompatibilitas pustaka Ascon. Saya menggunakan **Gemini (Google)** untuk [ISI: bagian yang dibantu Gemini].

## 13. Referensi
1. M. Dworkin, "Recommendation for Block Cipher Modes of Operation: Galois/Counter Mode (GCM) and GMAC," NIST SP 800-38D, 2007.
2. A. Biryukov, D. Dinu, D. Khovratovich, S. Josefsson, "Argon2 Memory-Hard Function for Password Hashing and Proof-of-Work Applications," RFC 9106, 2021.
3. Y. Nir, A. Langley, "ChaCha20 and Poly1305 for IETF Protocols," RFC 8439, 2018.
4. NIST, "Ascon-Based Lightweight Cryptography Standards for Constrained Devices," NIST SP 800-232.
5. A. Popov, "Prohibiting RC4 Cipher Suites," RFC 7465, 2015.
6. Pustaka: `cryptography` (https://cryptography.io), `argon2-cffi`, pyascon (https://github.com/meichlseder/pyascon, CC0), vektor uji Ascon dari https://github.com/ascon/ascon-c (CC0).
