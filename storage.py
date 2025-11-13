"""
storage.py

Responsible for appending JSONL metric records and rotating files based on max size
or date suffix. Provides a simple API: Storage(path, max_size_bytes).append(record)
"""

from __future__ import annotations

import json
import os
import time
from typing import Dict, Any, Optional


class Storage:
    def __init__(self, base_path: str = "metrics.jsonl", max_size_bytes: int = 10 * 1024 * 1024):
        self.base_path = base_path
        self.max_size_bytes = int(max_size_bytes)
        self.current_path = self.base_path
        self._open_file()

    def _open_file(self):
        # If file exists and exceeds max size, rotate
        if os.path.exists(self.base_path) and os.path.getsize(self.base_path) >= self.max_size_bytes:
            self._rotate()
        self.fp = open(self.current_path, "a", buffering=1, encoding="utf-8")

    def _rotate(self):
        ts = int(time.time())
        # Ensure unique rotated filename (avoid collisions, especially on Windows)
        counter = 0
        while True:
            new_name = f"{self.base_path}.{ts}" if counter == 0 else f"{self.base_path}.{ts}.{counter}"
            if not os.path.exists(new_name):
                break
            counter += 1

        # Move the base file to new name if exists
        if os.path.exists(self.base_path):
            os.rename(self.base_path, new_name)
        self.current_path = self.base_path

    def append(self, record: Dict[str, Any]):
        # Ensure rotation if needed
        self.fp.flush()
        try:
            size = os.path.getsize(self.current_path)
        except FileNotFoundError:
            size = 0
        if size >= self.max_size_bytes:
            self.fp.close()
            self._rotate()
            self._open_file()

        # Write JSON line and sync
        line = json.dumps(record, ensure_ascii=False)
        if not line.endswith("\n"):
            line += "\n"
        self.fp.write(line)
        try:
            self.fp.flush()
            os.fsync(self.fp.fileno())
        except Exception:
            # Not fatal if fsync isn't available in the environment
            pass

    def close(self):
        try:
            self.fp.close()
        except Exception:
            pass


# Convenience functions for a quick append
def append_to(base_path: str, record: Dict[str, Any], max_size_bytes: Optional[int] = None):
    s = Storage(base_path=base_path, max_size_bytes=(max_size_bytes or 10 * 1024 * 1024))
    s.append(record)
    s.close()
