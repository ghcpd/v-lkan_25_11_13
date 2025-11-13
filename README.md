# System Metrics Collector (Python)

This project collects local system metrics (CPU, memory, disk, network) and writes them as JSONL records for time-series analysis. Includes a reporter to aggregate metrics and pytest-based tests for validation.

Files
- `collector.py`: main metric collection module. Uses `psutil` to gather metrics and can be run as a script.
- `storage.py`: JSONL writer with file rotation.
- `reporter.py`: summarises JSONL metrics over a window and produces JSON report.
- `config.json`: configuration for interval, output directory, rotation settings.
- `tests/`: pytest unit and integration tests.
- `run_metrics.sh`: start collector using `config.json`.
- `run_tests.sh`: run tests and generate a JSON test report `test_report_template.json`.
- `run_test.sh`: demo end-to-end test.
- `setup.sh`: set up a venv and install requirements.
- `Dockerfile`: containerized environment for running the collector.
- `requirements.txt`: Python dependencies.
- `test_report_template.json`: template for test results.

Usage
1. Install dependencies (recommended: virtualenv):

    bash setup.sh

2. Start the collector (foreground):

    bash run_metrics.sh

3. Generate a summary report:

    python reporter.py --config config.json --window 60 --out myreport.json

4. Run tests:

    bash run_tests.sh

5. Demo end-to-end:

    bash run_test.sh

Configuration (`config.json`)
- `collection_interval`: seconds between samples (int)
- `output_dir`: where JSONL files are written
- `jsonl_file_prefix`: file prefix (default `metrics`)
- `rotate_max_bytes`: rotate when file exceeds N bytes
- `rotate_count`: keep N rotated files

Development & Testing
- Tests are in `tests/`. Run `pytest` to execute.
- Use `run_test.sh` for a complete demo that includes collection, reporting, and tests.

Notes
- The collector runs under normal user permissions and uses `psutil` (no admin/root required).
- Disk usage collection may skip some partitions if access is restricted.
