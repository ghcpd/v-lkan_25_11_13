"""
run_metrics.py

Small CLI to run the collector using `config.json` and write JSONL to a file using `Storage`.

Options:
   --config FILE : path to config.json
   --duration N : seconds to run (optional, default run forever)
"""

from __future__ import annotations

import argparse
import json
import os
import signal
import sys
import time
from typing import Any

from collector import Collector
from storage import Storage


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="config.json")
    parser.add_argument("--duration", type=int, default=None, help="duration in seconds to run")
    parser.add_argument("--output", default=None)
    args = parser.parse_args(argv)

    with open(args.config, "r", encoding="utf-8") as f:
        cfg = json.load(f)

    interval = cfg.get("interval", 5)
    output = args.output or cfg.get("output", "metrics.jsonl")
    max_size = cfg.get("max_size_bytes", 10 * 1024 * 1024)

    collector = Collector(interval=float(interval))
    storage = Storage(output, max_size_bytes=max_size)

    running = True

    def _handle_sig(sig, frame):
        nonlocal running
        running = False

    signal.signal(signal.SIGINT, _handle_sig)
    signal.signal(signal.SIGTERM, _handle_sig)

    try:
        start = time.time()
        while running:
            rec = collector.collect_once()
            storage.append(rec)
            if args.duration and (time.time() - start) > args.duration:
                break
            time.sleep(float(interval))
    finally:
        storage.close()


if __name__ == "__main__":
    main()
