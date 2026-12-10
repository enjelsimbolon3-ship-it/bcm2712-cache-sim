"""Test Modul 4 (Anggota 4): sweep eksperimen menghasilkan tabel yang benar."""
from config import BCM2712
from experiments import daftar_ukuran, sweep

KB = 1024


def test_daftar_ukuran_kelipatan_line():
    u = daftar_ukuran(4 * KB, 64 * KB, per_oktaf=2)
    assert u[0] == 4 * KB and u[-1] == 64 * KB
    assert all(x % 64 == 0 for x in u)


def test_sweep_proporsi_hit_berjumlah_satu():
    df = sweep(BCM2712, [16 * KB, 128 * KB])
    total = df[["hit_L1D", "hit_L2", "hit_L3", "hit_DRAM"]].sum(axis=1)
    assert ((total - 1).abs() < 1e-9).all()
