import os
import time
import tempfile
from collector import Collector
from storage import JSONLStorage


def test_collect_once_basic():
    tmpdir = tempfile.mkdtemp()
    storage = JSONLStorage(output_dir=tmpdir, prefix='tmetrics', rotate_max_bytes=1024*1024, rotate_count=2)
    collector = Collector(storage=storage, interval=1)
    rec = collector.collect_once()
    assert 'timestamp' in rec
    assert isinstance(rec['timestamp'], int)
    assert 'cpu' in rec and 'total' in rec['cpu']
    assert 'memory' in rec and 'total' in rec['memory']
    assert 'disk' in rec and isinstance(rec['disk'], dict)
    assert 'network' in rec and isinstance(rec['network'], dict)


def test_run_collects_data(tmp_path):
    storage = JSONLStorage(output_dir=str(tmp_path), prefix='tmetrics', rotate_max_bytes=1024, rotate_count=2)
    collector = Collector(storage=storage, interval=1)
    # run collector for 3 seconds
    collector.run(duration=3)
    files = storage.list_files()
    assert len(files) >= 1
    records = storage.read_all()
    assert len(records) >= 1
    # verify timestamp monotonicity
    timestamps = [r['timestamp'] for r in records]
    assert all(timestamps[i] <= timestamps[i+1] for i in range(len(timestamps)-1))
