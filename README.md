# System Metrics Collection Framework

A comprehensive Python framework for continuously collecting system metrics (CPU, memory, disk, network), storing them in JSONL format with timestamps, generating aggregated reports, and providing automated testing infrastructure.

## Features

- **Continuous Metric Collection**: Gathers CPU, memory, disk, and network metrics at configurable intervals
- **Structured Data Storage**: Outputs metrics in JSON Lines (JSONL) format with timestamps for time-series analysis
- **Report Generation**: Creates aggregated statistics from collected metrics
- **File Rotation**: Automatically rotates metric files based on size limits
- **Comprehensive Testing**: Includes unit tests, integration tests, and data integrity validation
- **Multi-Platform**: Works on Linux, macOS, and Windows
- **Docker Support**: Containerized environment for easy deployment
- **User-Friendly**: Runs under normal user permissions (no root/admin required)

## Project Structure

```
v-lkan_25_11_13/
├── src/
│   ├── collector.py       # Metrics collection module
│   ├── storage.py         # JSONL storage and file management
│   ├── reporter.py        # Report generation module
│   └── __init__.py
├── tests/
│   ├── test_metrics.py    # Unit and integration tests
│   └── __init__.py
├── data/                  # Output directory for metrics
├── run_metrics.py         # Main daemon script
├── setup.sh/setup.bat     # Environment setup scripts
├── run_metrics.sh/run_metrics.bat   # Metrics collection runners
├── run_test.sh/run_test.bat         # Test and demo runners
├── config.json            # Configuration file
├── requirements.txt       # Python dependencies
├── Dockerfile             # Container image definition
├── test_report_template.json  # Test result template
└── README.md             # This file
```

## Installation

### Quick Start (Linux/macOS)

```bash
# Run setup script
bash setup.sh

# Activate virtual environment
source venv/bin/activate
```

### Quick Start (Windows)

```cmd
# Run setup script
setup.bat

# Activate virtual environment
venv\Scripts\activate.bat
```

### Docker Setup

```bash
# Build the Docker image
docker build -t metrics-collector .

# Run the container
docker run -v $(pwd)/data:/app/data metrics-collector

# Run for a specific duration (e.g., 10 minutes)
docker run -v $(pwd)/data:/app/data metrics-collector python run_metrics.py --duration 600
```

## Usage

### Start Metrics Collection (Windows)

```cmd
# Collect for 5 minutes (300 seconds)
python run_metrics.py --duration 300

# Or use the convenience script (defaults to 5 minutes)
run_metrics.bat
```

### Start Metrics Collection (Linux/macOS)

```bash
# Collect for 5 minutes (300 seconds)
python run_metrics.py --duration 300

# Or use the convenience script
bash run_metrics.sh 300
```

### Generate Reports

```bash
# Generate report from the latest metrics file
python run_metrics.py --report data/report.json

# Generate report from a specific file
python run_metrics.py --report data/report.json --input data/metrics_20231113_120000.jsonl
```

### Run Tests (Windows)

```cmd
# Run the complete test suite with demo
run_test.bat

# Or run pytest directly
pytest tests\ -v --cov=src
```

### Run Tests (Linux/macOS)

```bash
# Run the complete test suite with demo
bash run_test.sh

# Or run pytest directly
pytest tests/ -v --cov=src
```

## Configuration

Edit `config.json` to customize behavior:

```json
{
  "collection_interval_seconds": 5,    # How often to collect metrics
  "output_dir": "data",                 # Where to store metrics
  "max_file_size_mb": 10,               # Max size before file rotation
  "report_window_minutes": 5,           # Time window for aggregation
  "enable_logging": true,               # Enable/disable logging
  "log_level": "INFO",                  # Logging level
  "log_file": "metrics_collector.log"   # Log file path
}
```

## Collected Metrics

### CPU Metrics
- **total**: Overall CPU usage percentage (0-100)
- **per_core**: Per-core CPU usage percentages

### Memory Metrics
- **total**: Total system memory in bytes
- **used**: Used memory in bytes
- **free**: Free memory in bytes
- **available**: Available memory in bytes

### Disk Metrics
Per partition:
- **total**: Total disk space in bytes
- **used**: Used disk space in bytes
- **free**: Free disk space in bytes

### Network Metrics
Per interface:
- **bytes_sent**: Total bytes transmitted
- **bytes_recv**: Total bytes received

## Example JSONL Record

```json
{
  "timestamp": 1731462200,
  "cpu": {"total": 35.5, "per_core": [20.0, 50.0, 30.0, 42.0]},
  "memory": {"total": 16384, "used": 8192, "free": 4096, "available": 8192},
  "disk": {"C:": {"total": 512000, "used": 256000, "free": 256000}},
  "network": {"eth0": {"bytes_sent": 1234567, "bytes_recv": 2345678}}
}
```

## Example Report Output

```json
{
  "generated_at": "2023-11-13T12:30:45.123456",
  "record_count": 120,
  "window_minutes": 5,
  "cpu": {
    "avg": 35.2,
    "min": 20.5,
    "max": 55.8
  },
  "memory": {
    "avg_used": 8192,
    "max_used": 9000,
    "min_available": 7000,
    "avg_available": 8100
  },
  "disk": {
    "C:": {
      "avg_used": 256000,
      "avg_free": 256000
    }
  },
  "network": {
    "eth0": {
      "bytes_sent": 123456,
      "bytes_recv": 234567
    }
  }
}
```

## Testing

The framework includes comprehensive automated tests:

### Unit Tests
- **MetricsCollector**: CPU, memory, disk, network metric collection
- **StorageManager**: JSONL writing, file rotation, reading
- **ReportGenerator**: Aggregation and report generation

### Integration Tests
- Complete collection-to-storage pipeline
- Collection-to-report pipeline

### Data Integrity Checks
- JSONL format validation
- Timestamp validation
- Metric completeness
- Value range validation

### Run Tests

```bash
# Run all tests with coverage
pytest tests/ -v --cov=src --cov-report=html

# Run specific test file
pytest tests/test_metrics.py -v

# Run specific test class
pytest tests/test_metrics.py::TestMetricsCollector -v

# Run specific test
pytest tests/test_metrics.py::TestMetricsCollector::test_get_cpu_metrics -v
```

### Test Coverage

Run the test suite with coverage reporting:

```bash
# Generate coverage report
pytest tests/ --cov=src --cov-report=html

# Open coverage report
open htmlcov/index.html  # macOS/Linux
start htmlcov\index.html # Windows
```

## API Reference

### MetricsCollector

```python
from src.collector import MetricsCollector

collector = MetricsCollector()

# Collect all metrics
metrics = collector.collect()

# Or collect specific metrics
cpu_metrics = collector.get_cpu_metrics()
memory_metrics = collector.get_memory_metrics()
disk_metrics = collector.get_disk_metrics()
network_metrics = collector.get_network_metrics()
```

### StorageManager

```python
from src.storage import StorageManager

storage = StorageManager(output_dir="data", max_file_size=10*1024*1024)

# Write a metric
storage.write_metric(metric_dict)

# Write multiple metrics
storage.write_metrics_batch(metrics_list)

# Read metrics from file
metrics = storage.read_jsonl("data/metrics_20231113_120000.jsonl")

# Get latest file
latest = storage.get_latest_file()

# List all metric files
files = storage.list_files()
```

### ReportGenerator

```python
from src.reporter import ReportGenerator

reporter = ReportGenerator()

# Aggregate metrics over a time window
report = reporter.aggregate_metrics(metrics, window_minutes=5)

# Generate and save report
reporter.generate_report(metrics, output_file="report.json")
```

## Dependencies

- **psutil** (>=5.9.0): System metrics collection
- **pytest** (>=7.0.0): Testing framework
- **pytest-cov** (>=3.0.0): Code coverage for tests

All dependencies are automatically installed via `setup.sh` or `setup.bat`.

## System Requirements

- **Python**: 3.8 or higher
- **Operating System**: Linux, macOS, or Windows
- **Permissions**: Normal user permissions (no root/admin required)

## Performance Characteristics

- **Memory Usage**: ~50-100 MB (metrics collection only)
- **CPU Usage**: <1% during collection
- **Disk Space**: ~1-10 MB per hour of metrics (depends on number of interfaces and partitions)

## Troubleshooting

### Virtual Environment Issues

```bash
# Recreate virtual environment
rm -rf venv
bash setup.sh  # Linux/macOS
# OR
rmdir /s /q venv
setup.bat      # Windows
```

### Import Errors

Ensure the virtual environment is activated:

```bash
source venv/bin/activate  # Linux/macOS
# OR
venv\Scripts\activate.bat  # Windows
```

### Permission Errors

Make sure scripts are executable (Linux/macOS):

```bash
chmod +x setup.sh run_metrics.sh run_test.sh
```

### Docker Issues

```bash
# Check Docker is running
docker ps

# Build without cache
docker build --no-cache -t metrics-collector .

# Run with interactive shell
docker run -it metrics-collector /bin/bash
```

## Testing Infrastructure

### Test Report Template

See `test_report_template.json` for the structure used to aggregate test results. The template includes:
- Test execution metadata (date, duration, environment)
- Summary statistics (total, passed, failed, skipped, errors)
- Individual test results for each module
- Data integrity check results
- Code coverage metrics

## Example Workflow

```bash
# 1. Setup environment
bash setup.sh

# 2. Activate virtual environment
source venv/bin/activate

# 3. Run tests
bash run_test.sh

# 4. Start collection (background)
python run_metrics.py --duration 300 &

# 5. Later, generate report
python run_metrics.py --report data/report.json

# 6. View results
cat data/report.json
ls -lh data/metrics_*.jsonl
```

## Contributing

When extending the framework:

1. Add new metrics to `collector.py`
2. Update `storage.py` if changing file format
3. Add aggregation logic to `reporter.py`
4. Add tests to `tests/test_metrics.py`
5. Update `config.json` if adding new options
6. Update `README.md` with new features

## License

This project is provided as-is for system monitoring and analysis purposes.

## Support

For issues or questions:

1. Check the Troubleshooting section
2. Review test failures: `pytest tests/ -v`
3. Check logs: `tail -f metrics_collector.log`
4. Inspect data: `head -n 5 data/metrics_*.jsonl`

## Version History

**v1.0.0** (2023-11-13)
- Initial release
- Core metrics collection (CPU, memory, disk, network)
- JSONL storage with file rotation
- Report generation with aggregated statistics
- Comprehensive test suite
- Docker support
- Windows and Linux/macOS support