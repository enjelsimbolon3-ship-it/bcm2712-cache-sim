"""Modul 3 - Konfigurasi pembanding (baseline).

1. BCM2712 tanpa L3  : hanya mengubah satu faktor (L3 dihapus) untuk melihat
                       kontribusi L3 2 MB pada DSU.
2. RK3588 (klaster A76): SoC lain dari daftar tugas. Core A76 sama, tetapi L3
                       bersama 3 MB [S6]. Latensi L1/L2/L3 diasumsikan sama dengan
                       A76 pada BCM2712; latensi DRAM diasumsikan sama (asumsi).
"""
from dataclasses import replace
from config import BCM2712, L1D, L2, L3, SoCConfig

BCM2712_TANPA_L3 = replace(
    BCM2712,
    nama="BCM2712 tanpa L3 (ablasi)",
    levels=(L1D, L2),
    catatan=BCM2712.catatan + ["L3 dihapus untuk melihat kontribusinya."],
)

RK3588_A76 = SoCConfig(
    nama="RK3588 (klaster Cortex-A76)",
    frekuensi_ghz=2.4,
    levels=(L1D, L2, replace(L3, ukuran_byte=3 * 1024 * 1024, sumber="S6")),
    dram_latency_ns=BCM2712.dram_latency_ns,
    page_size_byte=4 * 1024,
    catatan=["L3 3 MB [S6]; latensi cache dan DRAM diasumsikan sama dengan BCM2712."],
)

SEMUA_KONFIGURASI = [BCM2712, BCM2712_TANPA_L3, RK3588_A76]
