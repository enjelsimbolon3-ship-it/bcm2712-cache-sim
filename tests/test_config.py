"""Test Modul 1 (Anggota 1): parameter BCM2712 konsisten dengan datasheet."""
from config import BCM2712, L1D, L2, L3


def test_ukuran_cache_sesuai_dokumentasi():
    assert L1D.ukuran_byte == 64 * 1024
    assert L2.ukuran_byte == 512 * 1024
    assert L3.ukuran_byte == 2 * 1024 * 1024


def test_jumlah_set_dihitung_benar():
    # 64 KB / 64 B / 4 way = 256 set
    assert L1D.jumlah_set == 256
    assert L2.jumlah_set == 1024
    assert L3.jumlah_set == 2048


def test_latensi_dram_dalam_cycle():
    # 120 ns x 2,4 GHz = 288 cycle
    assert BCM2712.dram_latency_cycle == 288
