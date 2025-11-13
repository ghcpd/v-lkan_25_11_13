import argparse
import json
import logging
import time
from pathlib import Path
from typing import Dict, Optional

import psutil

from storage import JsonlStorage

LOG = logging.getLogger(__name__)


class CollectorConfig:
    def __init__(self, interval_seconds: float, storage_path: Path, max_file_size_mb: int):
        self.interval_seconds = interval_seconds
        self.storage_path = storage_path
        self.max_file_size_mb = max_file_size_mb

    @property
    def max_file_size_bytes(self) -> int:
        return int(self.max_file_size_mb * 1024 * 1024)


class MetricCollector:
    def __init__(self, config: CollectorConfig):
        self.config = config
        self.storage = JsonlStorage(config.storage_path, max_bytes=config.max_file_size_bytes)
        LOG.debug("MetricCollector configured with interval=%s seconds", config.interval_seconds)

    def collect_snapshot(self) -> Dict:
        cpu_per_core = psutil.cpu_percent(interval=None, percpu=True)
        cpu_total = round(psutil.cpu_percent(interval=None), 2)

        memory = psutil.virtual_memory()
        disks = {}
        for partition in psutil.disk_partitions(all=False):
            try:
                usage = psutil.disk_usage(partition.mountpoint)
            except (PermissionError, OSError):
                LOG.warning("Skipping disk partition %s because it could not be read", partition.device)
                continue
            disks[partition.device] = {
                "total": usage.total,
                "used": usage.used,
                "free": usage.free,
            }

        network = {}
        for name, counters in psutil.net_io_counters(pernic=True).items():
            network[name] = {"bytes_sent": counters.bytes_sent, "bytes_recv": counters.bytes_recv}

        snapshot = {
            "timestamp": int(time.time()),
            "cpu": {"total": cpu_total, "per_core": cpu_per_core},
            "memory": {
                "total": memory.total,
                "used": memory.used,
                "free": memory.free,
                "available": memory.available,
            },
            "disk": disks,
            "network": network,
        }
        LOG.debug("Collected snapshot: %s", snapshot)
        return snapshot

    def run(self, iterations: Optional[int] = None) -> None:
        LOG.info("Starting metric collection loop")
        count = 0
        while iterations is None or count < iterations:
            record = self.collect_snapshot()
            self.storage.write(record)
            count += 1
            time.sleep(self.config.interval_seconds)


def load_config(config_path: Path) -> CollectorConfig:
    with config_path.open() as handle:
        raw = json.load(handle)
    collector = raw.get("collector", {})
    interval = collector.get("interval_seconds", 5)
    output_dir = Path(collector.get("output_dir", "data"))
    output_dir.mkdir(parents=True, exist_ok=True)
    filename = collector.get("jsonl_filename", "metrics.jsonl")
    max_file_size_mb = collector.get("max_file_size_mb", 10)
    storage_path = output_dir / filename
    return CollectorConfig(interval, storage_path, max_file_size_mb)


def main() -> None:
    parser = argparse.ArgumentParser(description="Continuously collect system metrics.")
    parser.add_argument("--config", type=Path, default=Path("config.json"))
    parser.add_argument(
        "--iterations",
        type=int,
        default=None,
        help="Optional number of snapshots to collect before exiting.",
    )
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
    config = load_config(args.config)
    collector = MetricCollector(config)
    collector.run(iterations=args.iterations)


if __name__ == "__main__":
    main()
