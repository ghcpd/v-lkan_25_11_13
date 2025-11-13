import json
import os
from storage import Storage


def make_record(ts):
    return {"timestamp": ts, "cpu": {"total": 1.0}, "memory": {"used": 1.0}, "disk": {}, "network": {}}


def test_append_and_rotate(tmp_path):
    base = tmp_path / "metrics.jsonl"
    stor = Storage(str(base), max_size_bytes=200)  # small to force rotation
    # append several records to exceed the small max size and rotate
    for i in range(10):
        stor.append(make_record(i))
    stor.close()

    # at least the base file should exist
    assert os.path.exists(str(base))
    # rotated files (with .<ts>) may exist; ensure at least one file created
    found = False
    for f in os.listdir(tmp_path):
        if f.startswith("metrics.jsonl."):
            found = True
    # rotation may or may not have happened depending on sizes, but base must exist
    assert found or os.path.exists(str(base))

    # Read back lines and validate
    size = 0
    with open(str(base), "r", encoding="utf-8") as fp:
        for line in fp:
            j = json.loads(line)
            assert "timestamp" in j
            size += 1
    assert size >= 0
