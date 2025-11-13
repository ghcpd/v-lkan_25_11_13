# System Metrics Collection Framework - Project Index

## Quick Navigation

### 📋 Documentation
- **README.md** - Complete usage guide and API documentation
- **DEVELOPMENT_SUMMARY.md** - Project completion report and feature overview

### 🔧 Core Implementation
- **src/collector.py** - Metrics collection module (CPU, memory, disk, network)
- **src/storage.py** - JSONL storage with file rotation
- **src/reporter.py** - Report generation with statistics aggregation
- **src/__init__.py** - Package initialization

### 🧪 Testing & Validation
- **tests/test_metrics.py** - 20 comprehensive unit and integration tests
- **test_report_template.json** - Template for test result aggregation
- **tests/__init__.py** - Test package initialization

### ⚙️ Configuration & Setup
- **config.json** - Application configuration (interval, paths, logging)
- **requirements.txt** - Python dependencies (psutil, pytest, pytest-cov)
- **setup.sh** - Linux/macOS environment setup script
- **setup.bat** - Windows environment setup script

### 🚀 Execution & Automation
- **run_metrics.py** - Main daemon script (collection + reporting)
- **run_metrics.sh** - Linux/macOS convenience runner
- **run_metrics.bat** - Windows convenience runner
- **run_test.sh** - Linux/macOS test runner with demo
- **run_test.bat** - Windows test runner with demo

### 🐳 Containerization
- **Dockerfile** - Docker image definition for containerized deployment

### 📁 Data Directory
- **data/** - Output directory for metrics and reports
  - metrics_*.jsonl - Collected system metrics
  - report.json - Generated aggregated report

## Getting Started (3 Steps)

### Step 1: Setup Environment
```bash
# Linux/macOS
bash setup.sh

# Windows
setup.bat
```

### Step 2: Run Tests
```bash
# Linux/macOS
bash run_test.sh

# Windows
run_test.bat
```

### Step 3: Collect Metrics
```bash
# Linux/macOS (collect for 5 minutes)
bash run_metrics.sh 300

# Windows (collect for 5 minutes)
run_metrics.bat

# Or use Python directly
python run_metrics.py --duration 300
```

## Key Features

✅ **Continuous Metrics Collection**
- CPU usage (total + per-core)
- Memory metrics (total, used, free, available)
- Disk metrics (per partition)
- Network metrics (per interface)

✅ **Structured Data Storage**
- JSON Lines (JSONL) format
- Timestamped records for time-series analysis
- Automatic file rotation

✅ **Report Generation**
- Aggregated statistics per time window
- JSON formatted output
- CPU/memory/disk/network summaries

✅ **Comprehensive Testing**
- 20 automated tests (all passing)
- Unit and integration tests
- Data integrity validation

✅ **Multi-Platform**
- Windows (native and Docker)
- Linux (native and Docker)
- macOS (native and Docker)

## Project Statistics

- **Total Files:** 14 source files + 6 script files
- **Lines of Code:** ~940 (core modules)
- **Test Coverage:** 20 comprehensive tests
- **Test Pass Rate:** 100% ✅
- **Dependencies:** 3 external packages

## File Descriptions

### Core Modules

**collector.py** (110 lines)
- MetricsCollector class
- Methods: get_cpu_metrics, get_memory_metrics, get_disk_metrics, get_network_metrics, collect()

**storage.py** (130 lines)
- StorageManager class
- Methods: write_metric, write_metrics_batch, read_jsonl, get_latest_file, list_files

**reporter.py** (190 lines)
- ReportGenerator class
- Methods: aggregate_metrics, generate_report
- Includes CPU, memory, disk, network aggregation

### Test Suite

**test_metrics.py** (530 lines)
- TestMetricsCollector: 6 tests
- TestStorageManager: 6 tests
- TestReportGenerator: 6 tests
- TestIntegration: 2 tests

### Execution Scripts

**run_metrics.py** (180 lines)
- MetricsCollectionDaemon class
- Command-line interface
- Signal handling for graceful shutdown

### Configuration

**config.json**
```json
{
  "collection_interval_seconds": 5,
  "output_dir": "data",
  "max_file_size_mb": 10,
  "report_window_minutes": 5,
  "enable_logging": true,
  "log_level": "INFO",
  "log_file": "metrics_collector.log"
}
```

## Common Commands

### Collect Metrics
```bash
python run_metrics.py --duration 300                    # Collect for 5 minutes
python run_metrics.py --duration 3600                   # Collect for 1 hour
```

### Generate Reports
```bash
python run_metrics.py --report output.json              # From latest file
python run_metrics.py --report output.json --input file.jsonl  # From specific file
```

### Run Tests
```bash
pytest tests/ -v                                        # Run all tests
pytest tests/test_metrics.py::TestMetricsCollector -v  # Run specific class
pytest tests/ --cov=src --cov-report=html             # With coverage
```

### Docker Operations
```bash
docker build -t metrics-collector .                     # Build image
docker run -v $(pwd)/data:/app/data metrics-collector  # Run container
```

## System Requirements

- **Python:** 3.8+
- **OS:** Windows, Linux, or macOS
- **Permissions:** Normal user (no root/admin required)
- **Disk Space:** ~10 MB per hour of metrics
- **Memory:** 50-100 MB during operation

## Architecture Overview

```
┌─────────────────────────────────────────┐
│   run_metrics.py (Main Daemon)          │
│   - Signal handling                     │
│   - Duration control                    │
│   - Configuration loading               │
└──────┬──────────────────────────────────┘
       │
       ├─────────────────────────────────────────┐
       │                                         │
       ▼                                         ▼
┌─────────────────────────┐  ┌──────────────────────────┐
│  MetricsCollector       │  │  StorageManager          │
│  - CPU metrics          │  │  - JSONL writing         │
│  - Memory metrics       │  │  - File rotation         │
│  - Disk metrics         │  │  - File reading          │
│  - Network metrics      │  │  - File listing          │
└──────────┬──────────────┘  └──────────┬───────────────┘
           │                            │
           │  collect()                 │  write_metric()
           └─────────┬──────────────────┘
                     │
                     ▼
            ┌─────────────────────┐
            │  data/              │
            │  ├─ metrics_*.jsonl │
            │  └─ report.json     │
            └─────────┬───────────┘
                      │
                      ▼
            ┌──────────────────────┐
            │  ReportGenerator     │
            │  - Aggregation       │
            │  - Statistics        │
            │  - Report writing    │
            └──────────────────────┘
```

## Testing Architecture

```
tests/test_metrics.py
├── TestMetricsCollector
│   ├── test_collector_initialization
│   ├── test_get_cpu_metrics
│   ├── test_get_memory_metrics
│   ├── test_get_disk_metrics
│   ├── test_get_network_metrics
│   └── test_collect_all_metrics
├── TestStorageManager
│   ├── test_storage_initialization
│   ├── test_write_single_metric
│   ├── test_write_metric_creates_valid_jsonl
│   ├── test_write_multiple_metrics
│   ├── test_read_jsonl
│   └── test_list_files
├── TestReportGenerator
│   ├── test_reporter_initialization
│   ├── test_aggregate_empty_metrics
│   ├── test_aggregate_single_metric
│   ├── test_aggregate_multiple_metrics
│   ├── test_aggregate_cpu_stats
│   └── test_generate_report_file
└── TestIntegration
    ├── test_full_collection_pipeline
    └── test_collection_to_report_pipeline
```

## Support & Troubleshooting

**Issue:** Virtual environment not found
```bash
rm -rf venv          # Linux/macOS
rmdir /s /q venv     # Windows
bash setup.sh        # or setup.bat
```

**Issue:** Import errors
```bash
source venv/bin/activate    # Linux/macOS
venv\Scripts\activate.bat   # Windows
```

**Issue:** Permission denied on scripts
```bash
chmod +x setup.sh run_metrics.sh run_test.sh  # Linux/macOS
```

**Issue:** No metrics collected
```bash
python run_metrics.py --duration 60           # Run longer
ls data/metrics_*.jsonl                       # Check files exist
```

## Version Information

- **Framework Version:** 1.0.0
- **Release Date:** 2025-11-13
- **Python Version:** 3.8+
- **Status:** Production Ready ✅

## Next Steps

1. Review README.md for complete documentation
2. Check DEVELOPMENT_SUMMARY.md for implementation details
3. Run `bash run_test.sh` (or `run_test.bat`) to validate installation
4. Start collecting metrics with `python run_metrics.py --duration 300`
5. Generate reports with `python run_metrics.py --report output.json`

---

**Questions?** Check the README.md or DEVELOPMENT_SUMMARY.md for detailed information.

**Ready to deploy?** Use the Dockerfile to containerize the application.

**Want to extend?** See the API Reference in README.md for integration points.
