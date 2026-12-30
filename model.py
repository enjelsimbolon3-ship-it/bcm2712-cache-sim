"""Modul 1 - Struktur data cache set-associative dengan penggantian LRU."""
from collections import OrderedDict
from config import CacheLevelConfig


class CacheLevel:
    """Satu tingkat cache: `jumlah_set` set, masing-masing berisi `ways` line (LRU)."""

    def __init__(self, cfg: CacheLevelConfig):
        self.cfg = cfg
        self.sets = [OrderedDict() for _ in range(cfg.jumlah_set)]
        self.hits = 0
        self.misses = 0
        self.evictions = 0

    def _index_tag(self, line_addr: int):
        return line_addr % self.cfg.jumlah_set, line_addr // self.cfg.jumlah_set

    def lookup(self, line_addr: int) -> bool:
        """Cek apakah line ada. Jika hit, line dipindah ke posisi MRU."""
        idx, tag = self._index_tag(line_addr)
        s = self.sets[idx]
        if tag in s:
            s.move_to_end(tag)
            self.hits += 1
            return True
        self.misses += 1
        return False

    def fill(self, line_addr: int) -> None:
        """Masukkan line; jika set penuh, buang line LRU."""
        idx, tag = self._index_tag(line_addr)
        s = self.sets[idx]
        if tag in s:
            s.move_to_end(tag)
            return
        if len(s) >= self.cfg.ways:
            s.popitem(last=False)
            self.evictions += 1
        s[tag] = True

    def reset_stats(self) -> None:
        self.hits = self.misses = self.evictions = 0

    @property
    def accesses(self) -> int:
        return self.hits + self.misses

    @property
    def hit_rate(self) -> float:
        return self.hits / self.accesses if self.accesses else 0.0
