"""
collector.py

Collects local system metrics using psutil and exposes an API to fetch
structured metric dictionaries.

Usage: import and call collect_once() for single point-in-time data or
create a Collector object to run continuously.
"""

from __future__ import annotations

import time
import psutil
from typing import Dict, Any, List


def float_or_none(x: Any) -> float:
    try:
        return float(x)
    except Exception:
        return 0.0


class Collector:
    def __init__(self, interval: float = 5.0):
        self.interval = float(interval)

    def collect_once(self) -> Dict[str, Any]:
        """Collect metrics for a single timestamp.

        Returns a dict matching the JSONL example in the requirements.
        """
        timestamp = int(time.time())

        # CPU percentages (total and per-core)
        cpu_total = psutil.cpu_percent(interval=None)
        per_core = psutil.cpu_percent(interval=None, percpu=True)

        # Memory metrics
        mem = psutil.virtual_memory()

        # Disk per partition
        disk_info: Dict[str, Dict[str, float]] = {}
        for part in psutil.disk_partitions(all=False):
            try:
                usage = psutil.disk_usage(part.mountpoint)
            except PermissionError:
                continue
            disk_info[part.device or part.mountpoint] = {
                "total": float(usage.total),
                "used": float(usage.used),
                "free": float(usage.free),
            }

        # Network stats per interface
        net_info: Dict[str, Dict[str, int]] = {}
        net_stats = psutil.net_io_counters(pernic=True)
        for iface, counters in net_stats.items():
            net_info[iface] = {
                "bytes_sent": int(counters.bytes_sent),
                "bytes_recv": int(counters.bytes_recv),
            }

        return {
            "timestamp": timestamp,
            "cpu": {
                "total": float_or_none(cpu_total),
                "per_core": [float_or_none(x) for x in per_core],
            },
            "memory": {
                "total": float_or_none(mem.total),
                "used": float_or_none(mem.used),
                "free": float_or_none(getattr(mem, "free", 0)),
                "available": float_or_none(getattr(mem, "available", mem.available)) if hasattr(mem, "available") else 0.0,
            },
            "disk": disk_info,
            "network": net_info,
        }

    def run_forever(self, output_func, duration: float | None = None):
        """Collect continuously and pass each record to `output_func`.

        output_func should accept a single dict argument.
        If duration is provided (in seconds), stop after duration seconds.
        """
        start_time = time.time()
        while duration is None or (time.time() - start_time) < duration:
            rec = self.collect_once()
            output_func(rec)
            time.sleep(self.interval)


# Convenience function
def collect_once(interval: float = 5.0) -> Dict[str, Any]:
    c = Collector(interval=interval)
    return c.collect_once()
