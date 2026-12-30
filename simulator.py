"""Modul 2 - Simulator utama hierarki cache Cortex-A76 (BCM2712).

Algoritma:
1. Setiap akses memori diubah menjadi alamat line (alamat // 64).
2. Line dicari mulai dari L1. Level pertama yang hit menentukan latensi akses
   (load-to-use latency level tersebut). Jika semua level miss, latensi = DRAM.
3. Setelah hit/miss, line diisi ke semua level di atas level yang memberi data
   (kebijakan fill sederhana, setara dengan load_from pada pycachesim).

Beban kerja meniru uji "random read" pada tinymembench/lmbench: array berukuran
N byte dibagi per 64 byte, lalu line dipilih secara acak seragam. Pola "siklik"
(permutasi tetap yang diulang, seperti pointer chase) juga disediakan untuk
memperlihatkan kelemahan penggantian LRU murni.
"""
from dataclasses import dataclass
import numpy as np

from config import SoCConfig
from model import CacheLevel


@dataclass
class HasilSimulasi:
    ukuran_array: int
    jumlah_akses: int
    total_cycle: int
    hit_per_level: dict
    akses_per_level: dict
    dram_access: int
    frekuensi_ghz: float

    @property
    def cycle_per_akses(self) -> float:
        return self.total_cycle / self.jumlah_akses

    @property
    def ns_per_akses(self) -> float:
        return self.cycle_per_akses / self.frekuensi_ghz


class CacheHierarchySimulator:
    def __init__(self, soc: SoCConfig):
        self.soc = soc
        self.levels = [CacheLevel(c) for c in soc.levels]
        self.dram_cycle = soc.dram_latency_cycle
        self.dram_access = 0

    def reset_stats(self) -> None:
        for lv in self.levels:
            lv.reset_stats()
        self.dram_access = 0

    def access(self, addr: int) -> int:
        """Satu akses baca. Mengembalikan latensi (cycle)."""
        line = addr // self.soc.levels[0].line_size
        hit_level = None
        for i, lv in enumerate(self.levels):
            if lv.lookup(line):
                hit_level = i
                break
        if hit_level is None:
            self.dram_access += 1
            latency = self.dram_cycle
            fill_upto = len(self.levels)
        else:
            latency = self.levels[hit_level].cfg.latency_cycle
            fill_upto = hit_level
        for lv in self.levels[:fill_upto]:
            lv.fill(line)
        return latency

    def run_trace(self, trace) -> int:
        total = 0
        for a in trace:
            total += self.access(int(a))
        return total


def buat_trace(ukuran_array: int, pola: str = "acak", line_size: int = 64,
               seed: int = 0) -> np.ndarray:
    """Alamat byte untuk satu putaran (sebanyak jumlah line) pada array `ukuran_array` byte.

    acak      : setiap akses memilih line secara acak seragam (dengan pengembalian)
    siklik    : permutasi acak tetap; dipakai berulang (pointer chase)
    berurutan : 0, 64, 128, ... (streaming)
    """
    n_line = max(1, ukuran_array // line_size)
    rng = np.random.default_rng(seed)
    if pola == "acak":
        urutan = rng.integers(0, n_line, size=n_line)
    elif pola == "siklik":
        urutan = rng.permutation(n_line)
    elif pola == "berurutan":
        urutan = np.arange(n_line)
    else:
        raise ValueError("pola harus 'acak', 'siklik', atau 'berurutan'")
    return urutan.astype(np.int64) * line_size


def simulasi_ukuran(soc: SoCConfig, ukuran_array: int, pola: str = "acak",
                    putaran_ukur: int = 2, seed: int = 0) -> HasilSimulasi:
    """Pemanasan 1 putaran (mengisi cache), lalu ukur `putaran_ukur` putaran."""
    sim = CacheHierarchySimulator(soc)
    ls = soc.levels[0].line_size
    sim.run_trace(buat_trace(ukuran_array, "siklik" if pola == "acak" else pola, ls, seed))  # warm-up
    sim.reset_stats()
    total = 0
    n = 0
    for p in range(putaran_ukur):
        trace = buat_trace(ukuran_array, pola, ls, seed if pola != "acak" else seed + 1 + p)
        total += sim.run_trace(trace)
        n += len(trace)
    return HasilSimulasi(
        ukuran_array=ukuran_array,
        jumlah_akses=n,
        total_cycle=total,
        hit_per_level={lv.cfg.nama: lv.hits for lv in sim.levels},
        akses_per_level={lv.cfg.nama: lv.accesses for lv in sim.levels},
        dram_access=sim.dram_access,
        frekuensi_ghz=soc.frekuensi_ghz,
    )


def amat_rumus(soc: SoCConfig, hasil: HasilSimulasi) -> float:
    """AMAT dengan rumus kuliah: sum(hit_i * lat_i) + dram * lat_dram, dibagi total akses."""
    total = sum(hasil.hit_per_level[c.nama] * c.latency_cycle for c in soc.levels)
    total += hasil.dram_access * soc.dram_latency_cycle
    return total / hasil.jumlah_akses
