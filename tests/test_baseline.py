"""Test Modul 3 (Anggota 3): konfigurasi pembanding."""
from baseline import BCM2712_TANPA_L3, RK3588_A76
from config import BCM2712
from simulator import simulasi_ukuran

MB = 1024 * 1024


def test_ablasi_tidak_punya_l3():
    assert [c.nama for c in BCM2712_TANPA_L3.levels] == ["L1D", "L2"]


def test_tanpa_l3_lebih_lambat_pada_1mb():
    assert simulasi_ukuran(BCM2712_TANPA_L3, 1 * MB).ns_per_akses > simulasi_ukuran(BCM2712, 1 * MB).ns_per_akses


def test_rk3588_l3_3mb_lebih_cepat_pada_2_5mb():
    u = int(2.5 * MB) // 64 * 64
    assert RK3588_A76.levels[-1].ukuran_byte == 3 * MB
    assert simulasi_ukuran(RK3588_A76, u).ns_per_akses < simulasi_ukuran(BCM2712, u).ns_per_akses
