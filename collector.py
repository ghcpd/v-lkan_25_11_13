import time
import json
import psutil
import os
from typing import Optional
from storage import JSONLStorage

class Collector:
    def __init__(self, storage: JSONLStorage, interval: int = 5):
        self.storage = storage
        self.interval = max(1, int(interval))
        self._running = False
        self._prev_net = None

    def collect_once(self):
        ts = int(time.time())
        cpu_total = psutil.cpu_percent(interval=None)
        cpu_per_core = psutil.cpu_percent(interval=None, percpu=True)
        vm = psutil.virtual_memory()
        memory = {
            'total': vm.total,
            'used': vm.used,
            'free': getattr(vm, 'free', vm.total - vm.used),
            'available': getattr(vm, 'available', vm.total - vm.used),
        }
        disk = {}
        try:
            partitions = psutil.disk_partitions(all=False)
            for p in partitions:
                try:
                    usage = psutil.disk_usage(p.mountpoint)
                    name = p.device or p.mountpoint
                    disk[name] = {
                        'total': usage.total,
                        'used': usage.used,
                        'free': usage.free,
                    }
                except Exception:
                    # skip if access denied
                    continue
        except Exception:
            pass

        net = {}
        try:
            counters = psutil.net_io_counters(pernic=True)
            now_net = {k: {'bytes_sent': v.bytes_sent, 'bytes_recv': v.bytes_recv} for k, v in counters.items()}
            if self._prev_net is None:
                # first sample, report absolute
                for iface, vals in now_net.items():
                    net[iface] = vals
            else:
                # compute delta
                for iface, vals in now_net.items():
                    prev = self._prev_net.get(iface)
                    if prev is not None:
                        net[iface] = {
                            'bytes_sent': max(0, vals['bytes_sent'] - prev['bytes_sent']),
                            'bytes_recv': max(0, vals['bytes_recv'] - prev['bytes_recv']),
                        }
                    else:
                        net[iface] = vals
            self._prev_net = now_net
        except Exception:
            pass

        record = {
            'timestamp': ts,
            'cpu': {
                'total': cpu_total,
                'per_core': cpu_per_core,
            },
            'memory': memory,
            'disk': disk,
            'network': net,
        }
        return record

    def run(self, duration: Optional[int] = None):
        self._running = True
        start = time.time()
        try:
            while self._running:
                rec = self.collect_once()
                self.storage.write(rec)
                if duration is not None:
                    if (time.time() - start) >= duration:
                        break
                time.sleep(self.interval)
        except KeyboardInterrupt:
            pass
        finally:
            self._running = False


if __name__ == '__main__':
    import argparse
    from storage import JSONLStorage
    import json

    parser = argparse.ArgumentParser(description='Simple local system metric collector')
    parser.add_argument('--config', default='config.json', help='Path to config.json')
    parser.add_argument('--duration', type=int, default=None, help='Duration in seconds to run')
    args = parser.parse_args()

    cfg = {}
    if os.path.exists(args.config):
        with open(args.config, 'r', encoding='utf-8') as f:
            cfg = json.load(f)

    interval = cfg.get('collection_interval', 5)
    output_dir = cfg.get('output_dir', './data')
    prefix = cfg.get('jsonl_file_prefix', 'metrics')
    rotate_max_bytes = cfg.get('rotate_max_bytes', 5 * 1024 * 1024)
    rotate_count = cfg.get('rotate_count', 5)

    storage = JSONLStorage(output_dir=output_dir, prefix=prefix, rotate_max_bytes=rotate_max_bytes, rotate_count=rotate_count)
    collector = Collector(storage=storage, interval=interval)
    print(f"Starting collector: interval={interval}s, output_dir={output_dir}")
    collector.run(duration=args.duration)
    print("Collector stopped")
