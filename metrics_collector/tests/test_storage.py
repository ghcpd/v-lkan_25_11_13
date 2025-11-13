from pathlib import Path

from storage import JsonlStorage


def test_jsonl_storage_rotation(tmp_path):
    path = tmp_path / "metrics.jsonl"
    storage = JsonlStorage(path, max_bytes=10)
    # First write occupies the base file
    storage.write({"value": "x" * 8})
    # Second write should trigger rotation because the file size already exceeds the limit
    storage.write({"value": "y" * 8})

    records = list(tmp_path.glob("metrics*.jsonl"))
    assert len(records) == 2
    current_file = path
    rotated_file = records[0] if records[0] != current_file else records[1]
    assert rotated_file != current_file
    assert rotated_file.stem.startswith("metrics-")
    assert current_file.exists()
