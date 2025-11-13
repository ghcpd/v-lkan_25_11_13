import json

from reporter import Reporter


def test_reporter_summary(tmp_path):
    metrics_file = tmp_path / "metrics.jsonl"
    entries = [
        {
            "timestamp": 1,
            "cpu": {"total": 10.0, "per_core": [5.0, 15.0]},
            "memory": {"total": 100, "used": 40, "free": 10, "available": 60},
            "disk": {"C:": {"total": 200, "used": 120, "free": 80}},
            "network": {"eth0": {"bytes_sent": 1000, "bytes_recv": 2000}},
        },
        {
            "timestamp": 3,
            "cpu": {"total": 20.0, "per_core": [10.0, 30.0]},
            "memory": {"total": 100, "used": 50, "free": 10, "available": 50},
            "disk": {"C:": {"total": 200, "used": 130, "free": 70}},
            "network": {"eth0": {"bytes_sent": 1500, "bytes_recv": 2500}},
        },
    ]
    metrics_file.write_text("\n".join(json.dumps(entry) for entry in entries), encoding="utf-8")

    reporter = Reporter(metrics_file, window_entries=2)
    summary = reporter.summarize()
    assert summary["window_start"] == 1
    assert summary["window_end"] == 3
    assert summary["cpu"]["average"] == 15.0
    assert summary["disk"]["C:"]["used"] == 125.0
    assert summary["network"]["eth0"]["bytes_sent_delta"] == 500

    output_path = tmp_path / "summary.json"
    reporter.write_summary(output_path)
    read_summary = json.loads(output_path.read_text(encoding="utf-8"))
    assert read_summary["entries"] == 2
