# Folder hasil

Folder ini berisi grafik (PNG) dan tabel (CSV) hasil eksperimen simulator hierarki cache Cortex-A76 pada BCM2712. Semua berkas dibuat otomatis oleh perintah `python run_all.py`.

| Berkas | Isi |
|---|---|
| e1_waktu_akses_bcm2712.png / .csv | E1: waktu akses rata-rata terhadap ukuran array (4 KB - 32 MB) |
| e2_hit_rate_per_level.png / .csv | E2: persentase akses yang dilayani L1D, L2, L3, dan DRAM |
| e3_perbandingan_konfigurasi.png / .csv | E3: BCM2712 vs BCM2712 tanpa L3 vs RK3588 |
| e4_sensitivitas_dram.csv | E4: pengaruh latensi DRAM 90/120/150 ns |
| e5_validasi_pycachesim.csv | E5: validasi jumlah hit dengan pycachesim |
| e6_pola_akses.csv | E6: pengaruh pola akses acak, siklik, dan berurutan |
