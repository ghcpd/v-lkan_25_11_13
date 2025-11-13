"""
reporter.py

Utilities for reading JSONL metrics output and creating aggregated JSON
summaries for a time window.

Usage: call `aggregate_metrics(file_paths, start_ts, end_ts)` to get summary dict.
"""

from __future__ import annotations

import json
import os
from typing import Dict, List, Any, Optional, Tuple


def _read_jsonl(paths: List[str]):
    for p in paths:
        if not os.path.exists(p):
            continue
        with open(p, "r", encoding="utf-8") as fp:
            for line in fp:
                line = line.strip()
                if not line:
                    continue
                try:
                    yield json.loads(line)
                except Exception:
                    continue


def _in_window(rec_ts: int, start_ts: Optional[int], end_ts: Optional[int]) -> bool:
    if start_ts is not None and rec_ts < start_ts:
        return False
    if end_ts is not None and rec_ts > end_ts:
        return False
    return True


def aggregate_metrics(paths: List[str], start_ts: Optional[int] = None, end_ts: Optional[int] = None) -> Dict[str, Any]:
    records = [r for r in _read_jsonl(paths) if _in_window(int(r.get("timestamp", 0)), start_ts, end_ts)]
    if not records:
        return {"count": 0, "start_ts": start_ts, "end_ts": end_ts, "summary": {}}

    count = len(records)

    # CPU aggregations: total average, per-core averages
    cpu_values = [float(r.get("cpu", {}).get("total", 0.0)) for r in records]
    avg_cpu_total = sum(cpu_values) / count if cpu_values else 0.0

    # Per-core: need to handle if missing length mismatches
    per_core_lists: List[List[float]] = []
    for r in records:
        per = r.get("cpu", {}).get("per_core", [])
        for idx, val in enumerate(per):
            if len(per_core_lists) <= idx:
                per_core_lists.append([])
            per_core_lists[idx].append(float(val))
    avg_per_core = [sum(lst) / len(lst) if lst else 0.0 for lst in per_core_lists]

    # Memory usage trends
    mem_used = [float(r.get("memory", {}).get("used", 0.0)) for r in records]
    mem_total = [float(r.get("memory", {}).get("total", 0.0)) for r in records]
    mem_avg = sum(mem_used) / count if mem_used else 0.0
    mem_min = min(mem_used) if mem_used else 0.0
    mem_max = max(mem_used) if mem_used else 0.0

    # Disk usages: average per device
    disk_acc: Dict[str, List[float]] = {}
    for r in records:
        for dev, info in (r.get("disk") or {}).items():
            disk_acc.setdefault(dev, []).append(float(info.get("used", 0.0)))
    disk_summary: Dict[str, Dict[str, float]] = {}
    for dev, vals in disk_acc.items():
        disk_summary[dev] = {
            "avg_used": sum(vals) / len(vals) if vals else 0.0,
            "min_used": min(vals) if vals else 0.0,
            "max_used": max(vals) if vals else 0.0,
        }

    # Network: total bytes sent / recv deltas per interface over the window
    net_first: Dict[str, Tuple[int, int]] = {}
    net_last: Dict[str, Tuple[int, int]] = {}
    for r in records:
        for iface, info in (r.get("network") or {}).items():
            bs = int(info.get("bytes_sent", 0))
            br = int(info.get("bytes_recv", 0))
            if iface not in net_first:
                net_first[iface] = (bs, br)
            net_last[iface] = (bs, br)
    net_summary: Dict[str, Dict[str, int]] = {}
    for iface in set(list(net_first.keys()) + list(net_last.keys())):
        fbs, fbr = net_first.get(iface, (0, 0))
        lbs, lbr = net_last.get(iface, (0, 0))
        net_summary[iface] = {
            "bytes_sent_delta": max(0, lbs - fbs),
            "bytes_recv_delta": max(0, lbr - fbr),
        }

    return {
        "count": count,
        "start_ts": start_ts or int(records[0]["timestamp"]),
        "end_ts": end_ts or int(records[-1]["timestamp"]),
        "summary": {
            "cpu": {"avg_total": avg_cpu_total, "avg_per_core": avg_per_core},
            "memory": {"avg_used": mem_avg, "min_used": mem_min, "max_used": mem_max, "total_avg": sum(mem_total) / len(mem_total) if mem_total else 0.0},
            "disk": disk_summary,
            "network": net_summary,
        },
    }


# Command-line convenience
if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("paths", nargs="+", help="JSONL files to read")
    parser.add_argument("--start-ts", type=int, default=None)
    parser.add_argument("--end-ts", type=int, default=None)
    args = parser.parse_args()
    out = aggregate_metrics(args.paths, args.start_ts, args.end_ts)
    print(json.dumps(out, ensure_ascii=False, indent=2))
