"""Test Modul 2 (Anggota 2): simulator hierarki cache."""
from config import BCM2712
from simulator import CacheHierarchySimulator, simulasi_ukuran, amat_rumus

KB, MB = 1024, 1024 * 1024


def test_akses_pertama_ke_dram_lalu_hit_l1():
    sim = CacheHierarchySimulator(BCM2712)
    assert sim.access(0) == BCM2712.dram_latency_cycle
    assert sim.access(8) == 4          # line yang sama -> L1 hit


def test_array_kecil_selalu_hit_l1():
    h = simulasi_ukuran(BCM2712, 32 * KB)
    assert h.cycle_per_akses == 4


def test_latensi_naik_saat_melewati_tiap_level():
    t = [simulasi_ukuran(BCM2712, u).ns_per_akses for u in (32 * KB, 256 * KB, 1 * MB, 8 * MB)]
    assert t[0] < t[1] < t[2] < t[3]


def test_amat_rumus_sama_dengan_simulasi():
    h = simulasi_ukuran(BCM2712, 1 * MB)
    assert abs(amat_rumus(BCM2712, h) - h.cycle_per_akses) < 1e-9
