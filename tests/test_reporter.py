import tempfile
import time
from storage import JSONLStorage
from reporter import generate_report


def sample_record(ts, cpu_total=10.0, used=200):
    return {'timestamp': ts, 'cpu': {'total': cpu_total, 'per_core': [cpu_total]}, 'memory': {'total': 1000, 'used': used, 'free': 800, 'available': 800}, 'disk': {'C:': {'total': 1000, 'used': used, 'free': 800}}, 'network': {'eth0': {'bytes_sent': 100, 'bytes_recv': 200}}}


def test_generate_report_all():
    tmpdir = tempfile.mkdtemp()
    storage = JSONLStorage(output_dir=tmpdir, prefix='rmetrics', rotate_max_bytes=1024*1024, rotate_count=2)
    now = int(time.time())
    storage.write(sample_record(now-10, cpu_total=20.0, used=300))
    storage.write(sample_record(now-5, cpu_total=40.0, used=500))
    report = generate_report(storage, window_seconds=None)
    assert report['count'] >= 2
    assert 'cpu' in report and 'avg_total' in report['cpu']
    assert report['cpu']['avg_total'] == (20.0 + 40.0) / 2


def test_generate_report_window(tmpdir):
    storage = JSONLStorage(output_dir=str(tmpdir), prefix='rmetrics', rotate_max_bytes=1024*1024, rotate_count=2)
    now = int(time.time())
    storage.write(sample_record(now-60, cpu_total=20.0))
    storage.write(sample_record(now-3, cpu_total=40.0))
    # window=10s should only include the last sample
    report = generate_report(storage, window_seconds=10)
    assert report['count'] == 1
    assert report['cpu']['avg_total'] == 40.0
