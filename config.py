"""Modul 1 - Parameter SoC Broadcom BCM2712 (Raspberry Pi 5).

Semua parameter diambil dari dokumentasi/sumber yang dicantumkan di SUMBER.
Nilai yang berupa asumsi ditandai secara eksplisit di field `catatan`.
"""
from dataclasses import dataclass, field

LINE_SIZE = 64  # byte per cache line, Cortex-A76 L1/L2/L3 [S3]


@dataclass(frozen=True)
class CacheLevelConfig:
    nama: str
    ukuran_byte: int
    ways: int
    latency_cycle: int
    line_size: int = LINE_SIZE
    sumber: str = ""

    @property
    def jumlah_line(self) -> int:
        return self.ukuran_byte // self.line_size

    @property
    def jumlah_set(self) -> int:
        return self.jumlah_line // self.ways


@dataclass(frozen=True)
class SoCConfig:
    nama: str
    frekuensi_ghz: float
    levels: tuple            # tuple[CacheLevelConfig, ...] dari L1 ke tingkat terakhir
    dram_latency_ns: float
    jumlah_core: int = 4
    page_size_byte: int = 16 * 1024
    catatan: list = field(default_factory=list)

    @property
    def dram_latency_cycle(self) -> int:
        return round(self.dram_latency_ns * self.frekuensi_ghz)

    def cycle_ke_ns(self, cycle: float) -> float:
        return cycle / self.frekuensi_ghz


SUMBER = {
    "S1": "Raspberry Pi Ltd., Processors: BCM2712 - 4x Cortex-A76 2.4 GHz, L1 64 KB I + 64 KB D, "
          "L2 512 KB/core, L3 2 MB shared. https://www.raspberrypi.com/documentation/computers/processors.html",
    "S2": "Raspberry Pi Ltd., The Linux kernel - kernel_2712.img memakai page size 16K. "
          "https://www.raspberrypi.com/documentation/linux/kernel/",
    "S3": "WikiChip, Cortex-A76 - L1D 64 KiB 4-way, 64 B line, 4 cycle; L2 8-way; L3 16-way di DSU. "
          "https://en.wikichip.org/wiki/arm_holdings/microarchitectures/cortex-a76",
    "S4": "Android Authority, Cortex-A76 deep dive - latensi L1 4, L2 9, L3 31 cycle. "
          "https://www.androidauthority.com/cortex-a76-deep-dive-870896/",
    "S5": "CNX Software (2024), sbc-bench Raspberry Pi 5 - latensi acak 16M ~119 ns. "
          "https://www.cnx-software.com/2024/08/27/comparison-of-raspberry-pi-5-with-2gb-and-8gb-ram-hardware-benchmarks-and-power-consumption/",
    "S6": "Turing Pi, RK3588 - L1/L2 privat per core, L3 bersama 3 MB. https://turingpi.com/?p=722245",
}

L1D = CacheLevelConfig("L1D", 64 * 1024, 4, 4, sumber="S1, S3, S4")
L2 = CacheLevelConfig("L2", 512 * 1024, 8, 9, sumber="S1, S3, S4")
L3 = CacheLevelConfig("L3", 2 * 1024 * 1024, 16, 31, sumber="S1, S3, S4")

BCM2712 = SoCConfig(
    nama="BCM2712 (Raspberry Pi 5)",
    frekuensi_ghz=2.4,
    levels=(L1D, L2, L3),
    dram_latency_ns=120.0,
    page_size_byte=16 * 1024,
    catatan=[
        "Latensi DRAM 120 ns didekati dari pengukuran sbc-bench [S5] (sudah termasuk efek TLB).",
        "Model mengabaikan prefetcher, TLB, dan out-of-order (semua akses dianggap serial/pointer chase).",
    ],
)
