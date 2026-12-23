# Simulator Hierarki Cache Cortex-A76 — Broadcom BCM2712 (Raspberry Pi 5)

Tugas Proyek Kelompok INF-1316 Organisasi dan Arsitektur Komputer, ITSB.
Topik simulasi (Lampiran No. 11): **simulator hierarki cache Cortex-A76: waktu akses
array berbagai ukuran untuk menunjukkan batas L1/L2/L3.**

## Cara menjalankan

### Di komputer sendiri

Butuh Python 3 dan Git.

```bash
git clone https://github.com/enjelsimbolon3-ship-it/bcm2712-cache-sim.git
cd bcm2712-cache-sim
pip install -r requirements.txt
python run_all.py            # semua eksperimen (±1 menit), hasil di folder hasil/
python run_all.py --cepat    # versi singkat untuk uji cepat
pytest -q                    # menjalankan seluruh unit test
```

### Di Google Colab

Buat notebook baru, lalu jalankan di satu sel:

```python
!git clone https://github.com/enjelsimbolon3-ship-it/bcm2712-cache-sim.git
%cd bcm2712-cache-sim
!pip install -r requirements.txt
!python run_all.py
```

Laporan eksperimen dapat dilihat di `laporan_eksperimen.ipynb`.

## Struktur folder

```
bcm2712-cache-sim/
├── config.py                  # parameter SoC BCM2712
├── model.py                   # cache set-associative LRU
├── simulator.py               # simulator hierarki L1/L2/L3/DRAM
├── baseline.py                # konfigurasi pembanding
├── experiments.py             # eksperimen E1-E6 dan grafik
├── run_all.py                 # menjalankan semua eksperimen
├── laporan_eksperimen.ipynb   # laporan dalam bentuk notebook
├── requirements.txt           # daftar library
├── KONTRIBUSI.md              # pembagian tugas anggota
├── hasil/                     # keluaran CSV dan PNG
└── tests/                     # unit test
```

## Struktur dan pembagian modul

| No | Modul | Berkas | Isi |
|----|-------|--------|-----|
| 1 | Model dan parameter SoC | `config.py`, `model.py` | Parameter BCM2712 beserta sumber; struktur cache set-associative LRU |
| 2 | Simulator utama | `simulator.py` | Penelusuran L1→L2→L3→DRAM, pembangkit trace, rumus AMAT |
| 3 | Pembanding (baseline) | `baseline.py` | BCM2712 tanpa L3 (ablasi) dan RK3588 (klaster A76, L3 3 MB) |
| 4 | Eksperimen dan visualisasi | `experiments.py`, `laporan_eksperimen.ipynb` | E1–E6, tabel CSV dan grafik PNG |
| 5 | Pengujian dan integrasi | `tests/`, `run_all.py`, `README.md`, `requirements.txt` | Unit test, validasi pycachesim, skrip utama |

## Parameter dan sumbernya

| Parameter | Nilai | Sumber |
|-----------|-------|--------|
| Jumlah core, frekuensi | 4 × Cortex-A76, 2,4 GHz | [S1] |
| L1D | 64 KB, 4-way, line 64 B, 4 cycle | [S1] [S3] [S4] |
| L2 (privat per core) | 512 KB, 8-way, 9 cycle | [S1] [S3] [S4] |
| L3 (bersama, di DSU) | 2 MB, 16-way, 31 cycle | [S1] [S3] [S4] |
| Latensi DRAM LPDDR4X | 120 ns ≈ 288 cycle | [S5] (didekati dari pengukuran) |
| Page size | 16 KB (`kernel_2712.img`) | [S2] |
| RK3588 L3 (pembanding) | 3 MB | [S6] |

- [S1] Raspberry Pi Ltd., *Processors: BCM2712*. https://www.raspberrypi.com/documentation/computers/processors.html
- [S2] Raspberry Pi Ltd., *The Linux kernel*. https://www.raspberrypi.com/documentation/linux/kernel/
- [S3] WikiChip, *Cortex-A76 – Microarchitectures*. https://en.wikichip.org/wiki/arm_holdings/microarchitectures/cortex-a76
- [S4] Android Authority, *Arm Cortex-A76 deep dive*. https://www.androidauthority.com/cortex-a76-deep-dive-870896/
- [S5] CNX Software (2024), *Raspberry Pi 5 2GB vs 8GB – benchmarks*. https://www.cnx-software.com/2024/08/27/comparison-of-raspberry-pi-5-with-2gb-and-8gb-ram-hardware-benchmarks-and-power-consumption/
- [S6] Turing Pi, *RK3588 architecture*. https://turingpi.com/?p=722245

## Model dan asumsi

1. Setiap akses dicari mulai L1D; level pertama yang hit menentukan latensi. Jika semua miss, latensi = DRAM.
2. Line diisi ke semua level di atas sumber data (setara `load_from` pada pycachesim). Penggantian LRU.
3. Beban kerja: array N byte dibagi per 64 B; line dipilih acak seragam (meniru uji *random read*).
   Pola `siklik` (pointer chase) dan `berurutan` tersedia untuk eksperimen E6.
4. Satu core, akses baca saja. Prefetcher, TLB, eksekusi *out-of-order*, dan kontensi antar-core tidak dimodelkan.
   Karena itu angka mutlak di atas L3 sedikit berbeda dari pengukuran nyata, tetapi posisi batas L1/L2/L3 tetap terlihat jelas.

## Eksperimen

| Kode | Isi | Keluaran |
|------|-----|----------|
| E1 | Waktu akses vs ukuran array 4 KB–32 MB | `hasil/e1_*.png/.csv` |
| E2 | Proporsi akses yang dilayani L1/L2/L3/DRAM | `hasil/e2_*.png/.csv` |
| E3 | BCM2712 vs BCM2712 tanpa L3 vs RK3588 | `hasil/e3_*.png/.csv` |
| E4 | Sensitivitas latensi DRAM 90/120/150 ns | `hasil/e4_*.csv` |
| E5 | Validasi silang jumlah hit dengan pycachesim | `hasil/e5_*.csv` |
| E6 | Pola akses acak vs siklik vs berurutan | `hasil/e6_*.csv` |

## Aturan kerja GitHub (ringkas)

- Setiap anggota bekerja di branch modulnya, misalnya `modul-1-config`, lalu membuat pull request ke `main`.
- Setiap pull request direview oleh minimal satu anggota lain sebelum di-merge.
- Commit dibuat bertahap dengan pesan yang jelas, misalnya `simulator: tambah kebijakan fill ke level atas`.
- Setiap penanggung jawab modul menjaga test miliknya tetap lulus (`pytest -q`).
