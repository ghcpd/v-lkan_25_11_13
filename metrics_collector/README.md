# Local Metrics Collection Framework

This project continuously samples system metrics and writes them to a JSONL store so you can track trends over time. It also includes reporting helpers, automated tests, and tooling to bootstrap the environment locally or inside a container.

## Key artifacts

- `collector.py`: runs the sampling loop using `psutil` and respects the interval / rotation rules defined in `config.json`.
- `storage.py`: appends JSON lines and triggers file rotation when the size limit is reached.
- `reporter.py`: summarizes a sliding window of the collected metrics into per-category averages.
- `config.json`: controls intervals, file paths, rotation thresholds, and the report window.
- `tests/`: unit tests for each component.
- `run_metrics.sh`: entry point to start continuous collection via the default config.
- `run_tests.sh`: executes `pytest`, emits `tests/results.xml`, and writes a populated `test_report.json`.
- `run_test.sh`: demo workflow that collects a few samples, runs the test suite, and regenerates reporter output.
- `setup.sh`: prepares the local Python environment by installing dependencies.
- `Dockerfile`: container recipe that installs requirements and launches the collector.
- `test_report_template.json`: blank test-report template that `run_tests.sh` fills in.

## Getting started

1. Run `./setup.sh` to ensure dependencies are installed.
2. Start continuous collection with `./run_metrics.sh`. The collector writes to `data/metrics.jsonl`.
3. Generate a summary on demand with `python reporter.py --config config.json`.

## Configuration

`config.json` exposes:

- `collector.interval_seconds`: delay between metric samples.
- `collector.output_dir` / `collector.jsonl_filename`: location for JSONL data.
- `collector.max_file_size_mb`: rotate when a file grows this large.
- `reporter.window_entries`: number of entries to aggregate for each summary run.
- `reporter.summary_file`: where the reporter writes its JSON output.

Modify these values when running in different environments.

## Testing

Execute `./run_tests.sh` to:

1. Run the pytest suite.
2. Capture test results to `tests/results.xml`.
3. Use `test_report_template.json` to emit a `test_report.json` artifact summarizing the suite.

For a full end-to-end demo (collector → tests → reporter), use `./run_test.sh`.

## Containerization

Build the container with:

```
docker build -t metrics-collector .
```

Then run it to start collecting by default.
