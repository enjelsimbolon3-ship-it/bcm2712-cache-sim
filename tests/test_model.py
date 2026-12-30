"""Test Modul 1 (Anggota 1): perilaku LRU pada satu set."""
from config import CacheLevelConfig
from model import CacheLevel


def test_lru_membuang_line_paling_lama():
    c = CacheLevel(CacheLevelConfig("uji", ukuran_byte=2 * 64, ways=2, latency_cycle=1))  # 1 set, 2 way
    for line in (0, 1):
        assert not c.lookup(line); c.fill(line)
    assert c.lookup(0)          # 0 menjadi MRU
    c.fill(2)                   # harus membuang 1 (LRU)
    assert c.lookup(0) and c.lookup(2) and not c.lookup(1)
    assert c.evictions == 1
