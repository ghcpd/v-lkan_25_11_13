import os
import tempfile
import json
from storage import JSONLStorage


def sample_record(ts):
    return {'timestamp': ts, 'cpu': {'total': 10.0, 'per_core': [10.0],}, 'memory': {'total': 1000, 'used': 200, 'free': 800, 'available': 800}, 'disk': {'C:': {'total': 1000, 'used': 200, 'free': 800}}, 'network': {'eth0': {'bytes_sent': 100, 'bytes_recv': 200}}}


def test_write_and_read(tmp_path):
    storage = JSONLStorage(output_dir=str(tmp_path), prefix='smetrics', rotate_max_bytes=1024*1024, rotate_count=2)
    for i in range(3):
        storage.write(sample_record(i))
    records = storage.read_all()
    assert len(records) == 3
    # verify fields
    for r in records:
        assert 'timestamp' in r
        assert 'cpu' in r


def test_rotation(tmp_path):
    storage = JSONLStorage(output_dir=str(tmp_path), prefix='smetrics', rotate_max_bytes=200, rotate_count=3)
    # write multiple large records to trigger rotation
    for i in range(50):
        storage.write(sample_record(i))
    files = storage.list_files()
    # there should be at least 2 files (current and a rotated one)
    assert len(files) >= 2
    # Ensure read_all includes records
    records = storage.read_all()
    assert len(records) >= 1
