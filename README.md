# [Judul Proyek]

> Final Project Kriptografi dan Keamanan Teknologi Informasi, Universitas Mataram
> **Nama:** [Nama Lengkap] · **NIM:** [NIM] · **Topik:** [1/2/3/4: nama topik] · **Kelas:** [B/C/D] · **Branch:** `[NIM]` · **Tag final:** `[NIM]-v1.0`

## 1. Latar Belakang dan Tujuan
[Konteks/studi kasus spesifik, masalah keamanan yang diselesaikan, dan tujuan aplikasi. 3–5 kalimat.]

## 2. Fitur
- [ ] Fitur inti 1
- [ ] Fitur inti 2
- [ ] Fitur tambahan (jika ada)

## 3. Threat Model
| Aset | Ancaman | Mekanisme penangkal |
|---|---|---|
| [contoh: isi file] | [penyerang membaca file curian] | [AES-256-GCM] |
| | | |

**Di luar cakupan:** [ancaman yang tidak ditangani, mis. malware/keylogger di perangkat pengguna]

## 4. Algoritma dan Parameter
| Kebutuhan | Algoritma | Parameter | Alasan pemilihan |
|---|---|---|---|
| Kerahasiaan + integritas | [AES-256-GCM] | [kunci 256 bit, nonce 96 bit acak] | |
| Penurunan kunci | [Argon2id] | [time_cost, memory_cost, parallelism, salt 16 byte] | |
| [Hash/Tanda tangan] | | | |

**Manajemen kunci:** [bagaimana kunci dibuat, disimpan, dan dilindungi; di mana salt/nonce disimpan]

## 5. Arsitektur
![Diagram arsitektur](docs/arsitektur.png)

[Penjelasan singkat alur data, mis. input → KDF → enkripsi → file output.]

## 6. Prasyarat
- Python [3.11+] / [bahasa lain]
- OS yang telah diuji: [macOS 15 / Windows 11 / Ubuntu 24.04]

## 7. Instalasi
```bash
git clone https://github.com/unram-if/kkti26-[b/c/d].git
cd kkti26-[b/c/d]
git switch [NIM]               # atau: git checkout [NIM]-v1.0
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## 8. Konfigurasi
[Salin `.env.example` menjadi `.env` jika diperlukan. Jelaskan setiap variabel. Tulis "Tidak ada konfigurasi" jika tidak ada.]

## 9. Cara Penggunaan
```bash
python src/main.py [perintah] [argumen]
```
[Contoh untuk setiap fitur beserta output yang diharapkan. Sertakan screenshot jika membantu.]

## 10. Pengujian
```bash
pytest -v
```
Ringkasan hasil (detail di [`tests/README.md`](tests/README.md), bukti di `results/`):

| No | Skenario | Status |
|---|---|---|
| 1 | Fungsi normal | Lulus/Gagal |
| 2 | Kunci/kredensial salah | |
| 3 | Manipulasi data | |
| 4 | Ancaman spesifik: [...] | |
| 5 | Kinerja | |

**Lingkungan uji:** [CPU, RAM, OS, versi Python, versi pustaka]

## 11. Keterbatasan
- [Contoh: keamanan bergantung pada kekuatan password pengguna]
- [Contoh: kunci tidak dihapus dari memori setelah dipakai]

## 12. Pernyataan Penggunaan AI
[Pilih salah satu:]
- Saya **tidak** menggunakan alat AI dalam proyek ini.
- Saya menggunakan **[nama alat, mis. ChatGPT/Claude/Copilot]** untuk **[bagian mana: mis. menjelaskan error, membuat kerangka tes, merapikan README]**. Seluruh kode dan hasil telah saya periksa dan saya pahami.

## 13. Referensi
1. [Referensi standar/pustaka yang digunakan]
