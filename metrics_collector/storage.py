import json
import time
from pathlib import Path
from typing import Any, Dict, Optional


class JsonlStorage:
    def __init__(self, file_path: Path, *, max_bytes: Optional[int] = None):
        self.file_path = file_path
        self.max_bytes = max_bytes
        self.file_path.parent.mkdir(parents=True, exist_ok=True)

    def _rotate_if_needed(self) -> None:
        if self.max_bytes and self.file_path.exists():
            size = self.file_path.stat().st_size
            if size >= self.max_bytes:
                rotated = self.file_path.with_name(
                    f"{self.file_path.stem}-{int(time.time())}{self.file_path.suffix}"
                )
                self.file_path.rename(rotated)

    def write(self, record: Dict[str, Any]) -> None:
        self._rotate_if_needed()
        line = json.dumps(record, separators=(",", ":"))
        with self.file_path.open("a", encoding="utf-8") as handle:
            handle.write(line + "\n")
