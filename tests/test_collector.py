import psutil
from collector import Collector


def test_collect_once_basic():
    c = Collector(interval=0.1)
    rec = c.collect_once()
    assert isinstance(rec, dict)
    assert "timestamp" in rec
    assert "cpu" in rec and "total" in rec["cpu"]
    assert isinstance(rec["cpu"]["total"], float)
    assert "per_core" in rec["cpu"]
    # per-core length must be consistent with psutil
    if hasattr(psutil, "cpu_count"):
        cpu_count = psutil.cpu_count(logical=True)
        assert len(rec["cpu"]["per_core"]) == cpu_count
    assert "memory" in rec and "total" in rec["memory"]
    assert "disk" in rec
    assert "network" in rec
