"""Test Modul 5 (Anggota 5): integrasi dan validasi silang dengan pycachesim."""
import pytest
from experiments import e5


def test_validasi_pycachesim_cocok(tmp_path, monkeypatch):
    pytest.importorskip("cachesim")
    import experiments
    monkeypatch.setattr(experiments, "OUT", str(tmp_path))
    t = e5(ukuran=(32 * 1024, 256 * 1024))
    assert t["cocok"].all()
