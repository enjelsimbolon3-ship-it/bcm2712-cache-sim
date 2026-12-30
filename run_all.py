"""Modul 5 - Menjalankan seluruh eksperimen dan mencetak ringkasan."""
import argparse
import pandas as pd
from config import BCM2712, SUMBER
from experiments import jalankan_semua

pd.set_option("display.width", 140)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--cepat", action="store_true", help="sweep kecil untuk uji cepat")
    a = ap.parse_args()
    print(f"Parameter {BCM2712.nama}: {BCM2712.frekuensi_ghz} GHz, DRAM {BCM2712.dram_latency_ns} ns "
          f"= {BCM2712.dram_latency_cycle} cycle")
    for c in BCM2712.levels:
        print(f"  {c.nama}: {c.ukuran_byte // 1024} KB, {c.ways}-way, {c.jumlah_set} set, {c.latency_cycle} cycle [{c.sumber}]")
    h = jalankan_semua(cepat=a.cepat)
    print("\nE1 - waktu akses vs ukuran array\n", h["E1"][["ukuran", "cycle_per_akses", "ns_per_akses"]].round(2).to_string(index=False))
    print("\nE2 - persentase akses dilayani tiap level\n", h["E2"].to_string(index=False))
    print("\nE3 - perbandingan konfigurasi (ns/akses)\n", h["E3"].round(2).to_string())
    if h["E4"] is not None:
        print("\nE4 - sensitivitas latensi DRAM (ns/akses)\n", h["E4"].to_string())
    print("\nE5 - validasi dengan pycachesim\n", h["E5"].to_string(index=False))
    if h["E6"] is not None:
        print("\nE6 - pola akses (ns/akses)\n", h["E6"].to_string())
    print(f"\nSelesai dalam {h['durasi_detik']:.1f} detik. Grafik dan CSV ada di folder hasil/.")
    print("\nSumber parameter:")
    for k, v in SUMBER.items():
        print(f"  [{k}] {v}")
