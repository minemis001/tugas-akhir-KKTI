# Skenario Pengujian

Jalankan semua tes: `pytest -v` (simpan output ke `results/hasil_pytest.txt` dengan `pytest -v | tee results/hasil_pytest.txt`).

| ID | Skenario | Langkah / Input | Hasil yang diharapkan | Hasil aktual | Status | Bukti |
|---|---|---|---|---|---|---|
| T1 | Fungsi normal | | | | Lulus/Gagal | `results/...` |
| T2 | Kunci/kredensial salah | | Ditolak, tanpa crash | | | |
| T3 | Manipulasi data (ubah 1 byte) | | Terdeteksi, ditolak | | | |
| T4 | Ancaman spesifik: [...] | | | | | |
| T5 | Kinerja | 3 ukuran data × 10 ulangan | Waktu rata-rata ± simpangan baku | | | `results/benchmark.csv` |

**Lingkungan uji:** CPU [...], RAM [...], OS [...], Python [...], cryptography [...]
