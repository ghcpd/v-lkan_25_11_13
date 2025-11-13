import os
import json
import time
from typing import List, Dict, Any, Optional
from storage import JSONLStorage


def agg_average(values: List[float]) -> Optional[float]:
    if not values:
        return None
    return sum(values) / len(values)


def aggregate_metrics(records: List[Dict[str, Any]]) -> Dict[str, Any]:
    if not records:
        return {}

    # CPU
    cpu_totals = [r['cpu']['total'] for r in records if 'cpu' in r and 'total' in r['cpu']]
    cpu_per_core_len = max((len(r['cpu'].get('per_core', [])) for r in records), default=0)
    cpu_per_core_lists = [[] for _ in range(cpu_per_core_len)]
    for r in records:
        per = r['cpu'].get('per_core', [])
        for i, v in enumerate(per):
            cpu_per_core_lists[i].append(v)

    avg_cpu_per_core = [agg_average(lst) for lst in cpu_per_core_lists]

    # Memory
    mem_used = [r['memory']['used'] for r in records if 'memory' in r and 'used' in r['memory']]
    mem_total = [r['memory']['total'] for r in records if 'memory' in r and 'total' in r['memory']]

    # Disk: average used bytes per partition across samples
    disk_stats = {}
    for r in records:
        for part, vals in r.get('disk', {}).items():
            ds = disk_stats.setdefault(part, {'total': [], 'used': [], 'free': []})
            ds['total'].append(vals.get('total'))
            ds['used'].append(vals.get('used'))
            ds['free'].append(vals.get('free'))

    disk_aggs = {}
    for part, ds in disk_stats.items():
        disk_aggs[part] = {
            'total_avg': agg_average([v for v in ds['total'] if v is not None]),
            'used_avg': agg_average([v for v in ds['used'] if v is not None]),
            'free_avg': agg_average([v for v in ds['free'] if v is not None]),
        }

    # Network: sum bytes in period
    net_stats = {}
    for r in records:
        for iface, vals in r.get('network', {}).items():
            ns = net_stats.setdefault(iface, {'bytes_sent': 0, 'bytes_recv': 0})
            sent = vals.get('bytes_sent') or 0
            recv = vals.get('bytes_recv') or 0
            ns['bytes_sent'] += sent
            ns['bytes_recv'] += recv

    out = {
        'count': len(records),
        'cpu': {
            'avg_total': agg_average(cpu_totals),
            'avg_per_core': avg_cpu_per_core,
        },
        'memory': {
            'avg_used': agg_average(mem_used),
            'avg_total': agg_average(mem_total),
        },
        'disk': disk_aggs,
        'network': net_stats,
    }
    return out


def generate_report(storage: JSONLStorage, window_seconds: Optional[int] = None) -> Dict[str, Any]:
    records = storage.read_all()
    if window_seconds is not None:
        now = int(time.time())
        records = [r for r in records if r.get('timestamp') and r.get('timestamp') >= now - window_seconds]
    return aggregate_metrics(records)


if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser(description='Generate summary report from JSONL metrics')
    parser.add_argument('--config', default='config.json', help='Path to config.json')
    parser.add_argument('--window', type=int, default=None, help='Window in seconds to aggregate')
    parser.add_argument('--out', default='report.json', help='Output report JSON file')
    args = parser.parse_args()

    cfg = {}
    if os.path.exists(args.config):
        with open(args.config, 'r', encoding='utf-8') as f:
            cfg = json.load(f)

    output_dir = cfg.get('output_dir', './data')
    prefix = cfg.get('jsonl_file_prefix', 'metrics')

    storage = JSONLStorage(output_dir=output_dir, prefix=prefix, rotate_max_bytes=cfg.get('rotate_max_bytes', 5*1024*1024), rotate_count=cfg.get('rotate_count', 5))
    report = generate_report(storage, window_seconds=args.window)
    with open(args.out, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, default=str)
    print(f"Report written to {args.out}")
