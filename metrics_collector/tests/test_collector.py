import json
import collector as collector_module
from types import SimpleNamespace

from collector import CollectorConfig, MetricCollector
from storage import JsonlStorage


class DummyNetworkCounters:
    def __init__(self, sent: int, recv: int):
        self.bytes_sent = sent
        self.bytes_recv = recv


def test_collect_snapshot_structure(tmp_path, monkeypatch):
    storage_path = tmp_path / "metrics.jsonl"
    config = CollectorConfig(interval_seconds=0.01, storage_path=storage_path, max_file_size_mb=1)
    metric_collector = MetricCollector(config)

    def fake_cpu_percent(interval=None, percpu=False):
        return [10.0, 20.0] if percpu else 15.0

    monkeypatch.setattr(collector_module.psutil, "cpu_percent", fake_cpu_percent)
    monkeypatch.setattr(
        collector_module.psutil,
        "virtual_memory",
        lambda: SimpleNamespace(total=100, used=40, free=20, available=60),
    )
    monkeypatch.setattr(
        collector_module.psutil,
        "disk_partitions",
        lambda all=False: [SimpleNamespace(device="C:", mountpoint="/")],
    )
    monkeypatch.setattr(
        collector_module.psutil,
        "disk_usage",
        lambda _: SimpleNamespace(total=500, used=250, free=250),
    )
    monkeypatch.setattr(
        collector_module.psutil,
        "net_io_counters",
        lambda pernic=True: {"eth0": DummyNetworkCounters(sent=1000, recv=2000)},
    )

    snapshot = metric_collector.collect_snapshot()
    assert snapshot["cpu"]["total"] == 15.0
    assert snapshot["cpu"]["per_core"] == [10.0, 20.0]
    assert snapshot["memory"]["total"] == 100
    assert snapshot["disk"]["C:"]["used"] == 250
    assert snapshot["network"]["eth0"]["bytes_sent"] == 1000

    storage = JsonlStorage(storage_path)
    storage.write(snapshot)
    contents = storage_path.read_text(encoding="utf-8").strip()
    assert json.loads(contents) == snapshot
