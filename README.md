# v-lkan_25_11_13

A minimal Python framework that continuously collects system metrics (CPU, Memory, Disk, Network), writes JSONL time-series records, and provides a reporter to aggregate metrics for time windows. Includes automated testing with pytest and helper scripts to run, package, and test the code.

## Quick Start

1. Create a virtual environment and install dependencies:
```sh
./setup.sh
```

2. Run metrics collector for 10 seconds:
```sh
./run_metrics.sh config.json 10
```

3. Generate a summary from collected JSONL:
```sh
python reporter.py metrics.jsonl --start-ts 0 --end-ts 9999999999 > summary.json
```

4. Run unit tests and create a JSON test report:
```sh
./run_tests.sh
```

## Files & Structure

- `collector.py` — main metric collection module
- `storage.py` — JSONL writer with file rotation
- `reporter.py` — summary aggregation from JSONL
- `config.json` — default configuration (collection interval, output path)
- `tests/` — pytest test cases
- `run_metrics.py` — CLI: run continuous collector
- `run_tests.py` — CLI: run pytest, generate `test_report_template.json`
- `Dockerfile` — container image for running the collector
- `setup.sh` / `run_metrics.sh` / `run_tests.sh` — convenience scripts
- `test_report_template.json` — format/template for test reporting

## API

- `Collector(interval).collect_once() -> dict` — collect a single metrics record
- `Storage(base_path, max_size_bytes).append(record)` — append a metric record to JSONL, with rotation
- `reporter.aggregate_metrics(paths, start_ts, end_ts)` — aggregate JSONL records into a summary

## Notes

- Uses `psutil` for cross-platform metrics collection and works under regular user privileges.
- JSONL output is line-delimited JSON for time-series analysis.
- The reporter performs simple averages and deltas for network interfaces across the time window.
