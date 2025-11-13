"""Unit and integration tests for metrics collection framework."""

import pytest
import json
import tempfile
import time
from pathlib import Path
import sys

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from collector import MetricsCollector
from storage import StorageManager
from reporter import ReportGenerator


class TestMetricsCollector:
    """Tests for MetricsCollector class."""

    def setup_method(self):
        """Set up test fixtures."""
        self.collector = MetricsCollector()

    def test_collector_initialization(self):
        """Test collector can be initialized."""
        assert self.collector is not None

    def test_get_cpu_metrics(self):
        """Test CPU metrics collection."""
        metrics = self.collector.get_cpu_metrics()
        
        assert "total" in metrics
        assert "per_core" in metrics
        assert isinstance(metrics["total"], float)
        assert isinstance(metrics["per_core"], list)
        assert len(metrics["per_core"]) > 0
        assert 0 <= metrics["total"] <= 100
        for core in metrics["per_core"]:
            assert 0 <= core <= 100

    def test_get_memory_metrics(self):
        """Test memory metrics collection."""
        metrics = self.collector.get_memory_metrics()
        
        assert "total" in metrics
        assert "used" in metrics
        assert "free" in metrics
        assert "available" in metrics
        
        assert metrics["total"] > 0
        assert metrics["used"] >= 0
        assert metrics["free"] >= 0
        assert metrics["available"] >= 0
        assert metrics["used"] <= metrics["total"]

    def test_get_disk_metrics(self):
        """Test disk metrics collection."""
        metrics = self.collector.get_disk_metrics()
        
        assert isinstance(metrics, dict)
        assert len(metrics) > 0  # Should have at least one disk
        
        for device, stats in metrics.items():
            assert "total" in stats
            assert "used" in stats
            assert "free" in stats
            assert stats["total"] > 0
            assert stats["used"] >= 0
            assert stats["free"] >= 0

    def test_get_network_metrics(self):
        """Test network metrics collection."""
        metrics = self.collector.get_network_metrics()
        
        assert isinstance(metrics, dict)
        assert len(metrics) > 0  # Should have at least one interface
        
        for interface, stats in metrics.items():
            assert "bytes_sent" in stats
            assert "bytes_recv" in stats
            assert stats["bytes_sent"] >= 0
            assert stats["bytes_recv"] >= 0

    def test_collect_all_metrics(self):
        """Test collecting all metrics at once."""
        metrics = self.collector.collect()
        
        assert "timestamp" in metrics
        assert "cpu" in metrics
        assert "memory" in metrics
        assert "disk" in metrics
        assert "network" in metrics
        
        assert isinstance(metrics["timestamp"], int)
        assert metrics["timestamp"] > 0


class TestStorageManager:
    """Tests for StorageManager class."""

    def setup_method(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        self.storage = StorageManager(output_dir=self.temp_dir, max_file_size=1024*1024)

    def teardown_method(self):
        """Clean up test files."""
        import shutil
        if Path(self.temp_dir).exists():
            shutil.rmtree(self.temp_dir)

    def test_storage_initialization(self):
        """Test storage manager can be initialized."""
        assert self.storage is not None
        assert Path(self.temp_dir).exists()

    def test_write_single_metric(self):
        """Test writing a single metric."""
        metric = {
            "timestamp": int(time.time()),
            "cpu": {"total": 25.5, "per_core": [20.0, 31.0]},
            "memory": {"total": 16384, "used": 8192, "free": 4096, "available": 8192},
            "disk": {"C:": {"total": 512000, "used": 256000, "free": 256000}},
            "network": {"eth0": {"bytes_sent": 1234567, "bytes_recv": 2345678}}
        }
        
        result = self.storage.write_metric(metric)
        assert result is True
        
        # Verify file exists and contains data
        filepath = self.storage.get_latest_file()
        assert Path(filepath).exists()

    def test_write_metric_creates_valid_jsonl(self):
        """Test that written metrics are valid JSONL."""
        metric = {
            "timestamp": int(time.time()),
            "cpu": {"total": 35.5, "per_core": [30.0, 41.0]},
            "memory": {"total": 16384, "used": 8192, "free": 4096, "available": 8192}
        }
        
        self.storage.write_metric(metric)
        
        # Read back and verify
        filepath = self.storage.get_latest_file()
        records = self.storage.read_jsonl(filepath)
        
        assert len(records) == 1
        assert records[0]["timestamp"] == metric["timestamp"]
        assert records[0]["cpu"]["total"] == metric["cpu"]["total"]

    def test_write_multiple_metrics(self):
        """Test writing multiple metrics."""
        metrics = [
            {
                "timestamp": int(time.time()),
                "cpu": {"total": 25.5, "per_core": [20.0, 31.0]},
                "memory": {"total": 16384, "used": 8192, "free": 4096, "available": 8192},
                "disk": {},
                "network": {}
            },
            {
                "timestamp": int(time.time()) + 1,
                "cpu": {"total": 30.0, "per_core": [25.0, 35.0]},
                "memory": {"total": 16384, "used": 8500, "free": 3884, "available": 7884},
                "disk": {},
                "network": {}
            }
        ]
        
        result = self.storage.write_metrics_batch(metrics)
        assert result == 2

    def test_read_jsonl(self):
        """Test reading JSONL files."""
        metrics = [
            {
                "timestamp": int(time.time()),
                "cpu": {"total": 25.5, "per_core": [20.0, 31.0]},
                "memory": {"total": 16384, "used": 8192, "free": 4096, "available": 8192},
                "disk": {},
                "network": {}
            },
            {
                "timestamp": int(time.time()) + 1,
                "cpu": {"total": 30.0, "per_core": [25.0, 35.0]},
                "memory": {"total": 16384, "used": 8500, "free": 3884, "available": 7884},
                "disk": {},
                "network": {}
            }
        ]
        
        self.storage.write_metrics_batch(metrics)
        filepath = self.storage.get_latest_file()
        
        records = self.storage.read_jsonl(filepath)
        assert len(records) == 2
        assert records[0]["cpu"]["total"] == 25.5
        assert records[1]["cpu"]["total"] == 30.0

    def test_list_files(self):
        """Test listing metric files."""
        metric = {
            "timestamp": int(time.time()),
            "cpu": {"total": 25.5, "per_core": [20.0, 31.0]},
            "memory": {"total": 16384, "used": 8192, "free": 4096, "available": 8192},
            "disk": {},
            "network": {}
        }
        
        self.storage.write_metric(metric)
        
        files = self.storage.list_files()
        assert len(files) > 0
        assert any("metrics_" in f for f in files)


class TestReportGenerator:
    """Tests for ReportGenerator class."""

    def setup_method(self):
        """Set up test fixtures."""
        self.reporter = ReportGenerator()

    def test_reporter_initialization(self):
        """Test reporter can be initialized."""
        assert self.reporter is not None

    def test_aggregate_empty_metrics(self):
        """Test aggregating empty metrics list."""
        report = self.reporter.aggregate_metrics([])
        
        assert "cpu" in report
        assert "memory" in report
        assert "disk" in report
        assert "network" in report
        assert report["record_count"] == 0

    def test_aggregate_single_metric(self):
        """Test aggregating a single metric."""
        metrics = [
            {
                "timestamp": int(time.time()),
                "cpu": {"total": 25.5, "per_core": [20.0, 31.0]},
                "memory": {"total": 16384, "used": 8192, "free": 4096, "available": 8192},
                "disk": {"C:": {"total": 512000, "used": 256000, "free": 256000}},
                "network": {"eth0": {"bytes_sent": 1234567, "bytes_recv": 2345678}}
            }
        ]
        
        report = self.reporter.aggregate_metrics(metrics)
        
        assert report["record_count"] == 1
        assert report["cpu"]["avg"] == 25.5
        assert report["memory"]["avg_used"] == 8192

    def test_aggregate_multiple_metrics(self):
        """Test aggregating multiple metrics."""
        metrics = [
            {
                "timestamp": int(time.time()),
                "cpu": {"total": 20.0, "per_core": [15.0, 25.0]},
                "memory": {"total": 16384, "used": 8000, "free": 4096, "available": 8384},
                "disk": {},
                "network": {}
            },
            {
                "timestamp": int(time.time()) + 1,
                "cpu": {"total": 30.0, "per_core": [25.0, 35.0]},
                "memory": {"total": 16384, "used": 8384, "free": 3712, "available": 8000},
                "disk": {},
                "network": {}
            },
            {
                "timestamp": int(time.time()) + 2,
                "cpu": {"total": 40.0, "per_core": [35.0, 45.0]},
                "memory": {"total": 16384, "used": 8768, "free": 3328, "available": 7616},
                "disk": {},
                "network": {}
            }
        ]
        
        report = self.reporter.aggregate_metrics(metrics)
        
        assert report["record_count"] == 3
        assert report["cpu"]["avg"] == 30.0  # Average of 20, 30, 40
        assert report["cpu"]["min"] == 20.0
        assert report["cpu"]["max"] == 40.0

    def test_aggregate_cpu_stats(self):
        """Test CPU aggregation statistics."""
        metrics = [
            {"timestamp": int(time.time()), "cpu": {"total": 10.0, "per_core": [5.0, 15.0]}, 
             "memory": {"total": 0, "used": 0, "free": 0, "available": 0},
             "disk": {}, "network": {}},
            {"timestamp": int(time.time()), "cpu": {"total": 50.0, "per_core": [45.0, 55.0]}, 
             "memory": {"total": 0, "used": 0, "free": 0, "available": 0},
             "disk": {}, "network": {}},
        ]
        
        report = self.reporter.aggregate_metrics(metrics)
        
        assert report["cpu"]["min"] == 10.0
        assert report["cpu"]["max"] == 50.0
        assert report["cpu"]["avg"] == 30.0

    def test_generate_report_file(self):
        """Test generating a report file."""
        metrics = [
            {
                "timestamp": int(time.time()),
                "cpu": {"total": 25.5, "per_core": [20.0, 31.0]},
                "memory": {"total": 16384, "used": 8192, "free": 4096, "available": 8192},
                "disk": {},
                "network": {}
            }
        ]
        
        temp_file = tempfile.mktemp(suffix=".json")
        result = self.reporter.generate_report(metrics, temp_file)
        
        assert result is True
        assert Path(temp_file).exists()
        
        # Verify file contents
        with open(temp_file, 'r') as f:
            report = json.load(f)
        
        assert report["record_count"] == 1
        assert "generated_at" in report
        
        Path(temp_file).unlink()


class TestIntegration:
    """Integration tests for the complete workflow."""

    def setup_method(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        self.collector = MetricsCollector()
        self.storage = StorageManager(output_dir=self.temp_dir)
        self.reporter = ReportGenerator()

    def teardown_method(self):
        """Clean up test files."""
        import shutil
        if Path(self.temp_dir).exists():
            shutil.rmtree(self.temp_dir)

    def test_full_collection_pipeline(self):
        """Test complete collection and storage pipeline."""
        # Collect metrics
        metrics = [self.collector.collect() for _ in range(3)]
        
        # Store metrics
        for metric in metrics:
            self.storage.write_metric(metric)
        
        # Verify storage
        filepath = self.storage.get_latest_file()
        stored_metrics = self.storage.read_jsonl(filepath)
        
        assert len(stored_metrics) == 3

    def test_collection_to_report_pipeline(self):
        """Test complete pipeline from collection to report generation."""
        # Collect metrics
        metrics = [self.collector.collect() for _ in range(5)]
        
        # Store metrics
        for metric in metrics:
            self.storage.write_metric(metric)
        
        # Generate report
        temp_report = tempfile.mktemp(suffix=".json")
        self.reporter.generate_report(metrics, temp_report)
        
        assert Path(temp_report).exists()
        
        # Verify report
        with open(temp_report, 'r') as f:
            report = json.load(f)
        
        assert report["record_count"] == 5
        assert "cpu" in report
        assert "memory" in report
        
        Path(temp_report).unlink()


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
