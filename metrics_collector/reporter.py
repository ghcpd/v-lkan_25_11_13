import argparse
import json
from collections import defaultdict
from pathlib import Path
from typing import Dict, List, Optional


class Reporter:
    def __init__(self, metrics_path: Path, window_entries: Optional[int] = None):
        self.metrics_path = metrics_path
        self.window_entries = window_entries

    def _load_entries(self) -> List[Dict]:
        if not self.metrics_path.exists():
            return []
        entries = []
        with self.metrics_path.open(encoding="utf-8") as handle:
            for line in handle:
                stripped = line.strip()
                if not stripped:
                    continue
                entries.append(json.loads(stripped))
        if self.window_entries:
            entries = entries[-self.window_entries :]
        return entries

    def summarize(self) -> Dict:
        entries = self._load_entries()
        if not entries:
            return {"message": "no data", "entries": 0}

        window_start = entries[0]["timestamp"]
        window_end = entries[-1]["timestamp"]

        cpu_total = sum(entry.get("cpu", {}).get("total", 0) for entry in entries) / len(entries)
        per_core_accum: List[float] = []
        per_core_counts: List[int] = []
        for entry in entries:
            per_core = entry.get("cpu", {}).get("per_core", [])
            for idx, value in enumerate(per_core):
                if idx >= len(per_core_accum):
                    per_core_accum.append(0.0)
                    per_core_counts.append(0)
                per_core_accum[idx] += value
                per_core_counts[idx] += 1
        per_core_avg = [
            round(per_core_accum[idx] / per_core_counts[idx], 2)
            for idx in range(len(per_core_accum))
        ]

        memory_accum = {"used": 0, "available": 0, "free": 0, "total": 0}
        for entry in entries:
            memory = entry.get("memory", {})
            for key in memory_accum:
                memory_accum[key] += memory.get(key, 0)
        memory_summary = {
            key: round(memory_accum[key] / len(entries), 2) for key in memory_accum
        }

        disk_summary: Dict[str, Dict[str, float]] = defaultdict(
            lambda: {"total": 0.0, "used": 0.0, "free": 0.0, "count": 0}
        )
        for entry in entries:
            for name, disk in entry.get("disk", {}).items():
                disk_summary[name]["total"] += disk.get("total", 0)
                disk_summary[name]["used"] += disk.get("used", 0)
                disk_summary[name]["free"] += disk.get("free", 0)
                disk_summary[name]["count"] += 1
        formatted_disks = {
            name: {
                field: round(values[field] / values["count"], 2) if field != "count" else int(values["count"])
                for field in ("total", "used", "free", "count")
            }
            for name, values in disk_summary.items()
            if values["count"]
        }

        network_summary: Dict[str, Dict[str, float]] = {}
        first_network = entries[0].get("network", {})
        last_network = entries[-1].get("network", {})
        for name in last_network:
            first = first_network.get(name, {"bytes_sent": 0, "bytes_recv": 0})
            last = last_network.get(name, {"bytes_sent": 0, "bytes_recv": 0})
            network_summary[name] = {
                "bytes_sent_delta": last.get("bytes_sent", 0) - first.get("bytes_sent", 0),
                "bytes_recv_delta": last.get("bytes_recv", 0) - first.get("bytes_recv", 0),
            }

        summary = {
            "window_start": window_start,
            "window_end": window_end,
            "cpu": {"average": round(cpu_total, 2), "per_core_average": per_core_avg},
            "memory": memory_summary,
            "disk": formatted_disks,
            "network": network_summary,
            "entries": len(entries),
        }
        return summary

    def write_summary(self, output_path: Path) -> None:
        summary = self.summarize()
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with output_path.open("w", encoding="utf-8") as handle:
            json.dump(summary, handle, indent=2)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate summaries from JSONL metric data.")
    parser.add_argument("--config", type=Path, default=Path("config.json"))
    parser.add_argument("--output", type=Path, default=Path("data/summary.json"))
    args = parser.parse_args()

    config_data = {}
    if args.config.exists():
        from json import load

        with args.config.open() as handle:
            config_data = load(handle)
    window = config_data.get("reporter", {}).get("window_entries")
    metrics_file = (
        Path(config_data.get("collector", {}).get("output_dir", "data"))
        / config_data.get("collector", {}).get("jsonl_filename", "metrics.jsonl")
    )
    summary_path = Path(config_data.get("reporter", {}).get("summary_file", args.output))
    reporter = Reporter(metrics_file, window)
    reporter.write_summary(summary_path)


if __name__ == "__main__":
    main()
