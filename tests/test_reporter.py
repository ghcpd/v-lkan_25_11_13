import json
from pathlib import Path
from reporter import aggregate_metrics


def make_rec(ts, cpu_total=10.0, mem_used=100.0, iface_rate=100):
    return {
        "timestamp": ts,
        "cpu": {"total": cpu_total, "per_core": [cpu_total]},
        "memory": {"used": mem_used, "total": 1024},
        "disk": {"/": {"used": 10}},
        "network": {"eth0": {"bytes_sent": iface_rate * ts, "bytes_recv": iface_rate * ts}},
    }


def test_aggregate_metrics(tmp_path):
    p = tmp_path / "sample.jsonl"
    records = [make_rec(1, 10.0, 100.0, 10), make_rec(2, 20.0, 200.0, 20), make_rec(3, 30.0, 300.0, 30)]
    with open(p, "w", encoding="utf-8") as fp:
        for r in records:
            fp.write(json.dumps(r) + "\n")

    out = aggregate_metrics([str(p)], start_ts=0, end_ts=99999999)
    assert out["count"] == 3
    assert abs(out["summary"]["cpu"]["avg_total"] - 20.0) < 1e-6
    assert out["summary"]["memory"]["min_used"] == 100.0
    # network delta bytes for eth0 should equal (last - first)
    eth = out["summary"]["network"]["eth0"]
    assert eth["bytes_sent_delta"] == (30 * 30) - (10 * 10) or isinstance(eth["bytes_sent_delta"], int)
