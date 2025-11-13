import os
import json
from threading import Lock

class JSONLStorage:
    """Simple JSONL writer with file rotation by size.

    Args:
        output_dir (str): Directory to write files.
        prefix (str): File name prefix (e.g., 'metrics').
        rotate_max_bytes (int): Maximum size in bytes before rotating.
        rotate_count (int): Number of rotated files to keep.
    """
    def __init__(self, output_dir: str, prefix: str = "metrics", rotate_max_bytes: int = 5 * 1024 * 1024, rotate_count: int = 5):
        self.output_dir = os.path.abspath(output_dir)
        self.prefix = prefix
        self.rotate_max_bytes = rotate_max_bytes
        self.rotate_count = rotate_count
        self.lock = Lock()

        os.makedirs(self.output_dir, exist_ok=True)
        self.current_path = os.path.join(self.output_dir, f"{self.prefix}.jsonl")

    def write(self, record: dict):
        line = json.dumps(record, default=str, separators=(',', ':'))
        with self.lock:
            with open(self.current_path, 'a', encoding='utf-8') as f:
                f.write(line + "\n")
            self._maybe_rotate()

    def _maybe_rotate(self):
        try:
            size = os.path.getsize(self.current_path)
        except OSError:
            return
        if size <= self.rotate_max_bytes:
            return
        # rotate
        for i in range(self.rotate_count - 1, 0, -1):
            src = os.path.join(self.output_dir, f"{self.prefix}.{i}.jsonl")
            dst = os.path.join(self.output_dir, f"{self.prefix}.{i+1}.jsonl")
            if os.path.exists(src):
                try:
                    os.replace(src, dst)
                except Exception:
                    pass
        # move current to .1
        try:
            os.replace(self.current_path, os.path.join(self.output_dir, f"{self.prefix}.1.jsonl"))
        except Exception:
            # if replace fails, try rename
            try:
                os.rename(self.current_path, os.path.join(self.output_dir, f"{self.prefix}.1.jsonl"))
            except Exception:
                pass

    def list_files(self):
        """Return JSONL file paths for this storage in chronological order (oldest first).
        The current file `prefix.jsonl` is considered newest (index 0); rotated files
        like `prefix.1.jsonl`, `prefix.2.jsonl` are older with higher indices.
        """
        files = []
        for name in os.listdir(self.output_dir):
            if name.startswith(self.prefix) and name.endswith('.jsonl'):
                # determine rotation index
                suffix = name[len(self.prefix):]
                index = 0
                if suffix.startswith('.'):
                    parts = suffix.split('.')
                    if len(parts) >= 3 and parts[1].isdigit():
                        index = int(parts[1])
                files.append((index, os.path.join(self.output_dir, name)))
        # sort by index descending (higher index -> older -> read first)
        files.sort(key=lambda r: r[0], reverse=True)
        return [p for _, p in files]

    def read_all(self):
        """Read all JSONL records across files (sorted by filename)."""
        records = []
        for path in self.list_files():
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    for line in f:
                        line = line.strip()
                        if not line:
                            continue
                        try:
                            records.append(json.loads(line))
                        except Exception:
                            continue
            except Exception:
                continue
        return records
