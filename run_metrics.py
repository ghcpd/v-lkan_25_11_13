#!/usr/bin/env python3
"""
Main metrics collection daemon.
Continuously collects system metrics and stores them in JSONL format.
"""

import json
import time
import logging
import argparse
import signal
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from collector import MetricsCollector
from storage import StorageManager
from reporter import ReportGenerator


def setup_logging(config: dict) -> None:
    """Set up logging configuration."""
    if config.get("enable_logging", True):
        log_level = getattr(logging, config.get("log_level", "INFO"))
        log_file = config.get("log_file", "metrics_collector.log")
        
        logging.basicConfig(
            level=log_level,
            format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )


class MetricsCollectionDaemon:
    """Main daemon for continuous metrics collection."""

    def __init__(self, config_file: str = "config.json"):
        """
        Initialize the daemon.
        
        Args:
            config_file: Path to configuration file.
        """
        self.config = self._load_config(config_file)
        setup_logging(self.config)
        
        self.logger = logging.getLogger(__name__)
        self.collector = MetricsCollector()
        self.storage = StorageManager(
            output_dir=self.config.get("output_dir", "data"),
            max_file_size=self.config.get("max_file_size_mb", 10) * 1024 * 1024
        )
        self.reporter = ReportGenerator()
        self.running = False
        
        # Register signal handlers
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)

    def _load_config(self, config_file: str) -> dict:
        """Load configuration from JSON file."""
        if not Path(config_file).exists():
            self.logger.warning(f"Config file not found: {config_file}. Using defaults.")
            return {
                "collection_interval_seconds": 5,
                "output_dir": "data",
                "max_file_size_mb": 10,
                "enable_logging": True,
                "log_level": "INFO"
            }
        
        try:
            with open(config_file, 'r') as f:
                return json.load(f)
        except Exception as e:
            print(f"Error loading config: {e}")
            return {}

    def _signal_handler(self, signum, frame):
        """Handle shutdown signals."""
        self.logger.info("Received shutdown signal. Stopping...")
        self.running = False

    def run(self, duration_seconds: int = None) -> None:
        """
        Run the metrics collection daemon.
        
        Args:
            duration_seconds: Run for specified duration (None = infinite).
        """
        self.running = True
        self.logger.info("Starting metrics collection daemon...")
        
        interval = self.config.get("collection_interval_seconds", 5)
        start_time = time.time()
        
        try:
            while self.running:
                # Check duration
                if duration_seconds and (time.time() - start_time) > duration_seconds:
                    self.logger.info(f"Reached duration limit ({duration_seconds}s)")
                    break
                
                # Collect metrics
                metrics = self.collector.collect()
                
                # Store metrics
                if self.storage.write_metric(metrics):
                    self.logger.debug(f"Stored metric at {metrics['timestamp']}")
                else:
                    self.logger.error("Failed to store metric")
                
                # Sleep before next collection
                time.sleep(interval)
        
        except KeyboardInterrupt:
            self.logger.info("Interrupted by user")
        except Exception as e:
            self.logger.error(f"Error during collection: {e}", exc_info=True)
        finally:
            self.logger.info("Metrics collection daemon stopped")

    def generate_report(self, input_file: str = None, output_file: str = "report.json") -> None:
        """
        Generate a report from collected metrics.
        
        Args:
            input_file: Input JSONL file (uses latest if not specified).
            output_file: Output report file path.
        """
        if not input_file:
            input_file = self.storage.get_latest_file()
        
        self.logger.info(f"Generating report from {input_file}")
        
        try:
            metrics = self.storage.read_jsonl(input_file)
            if self.reporter.generate_report(metrics, output_file):
                self.logger.info(f"Report generated: {output_file}")
            else:
                self.logger.error("Failed to generate report")
        except Exception as e:
            self.logger.error(f"Error generating report: {e}", exc_info=True)


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="System Metrics Collection Framework"
    )
    parser.add_argument(
        "--config",
        type=str,
        default="config.json",
        help="Path to configuration file (default: config.json)"
    )
    parser.add_argument(
        "--duration",
        type=int,
        default=None,
        help="Run for specified duration in seconds (default: infinite)"
    )
    parser.add_argument(
        "--report",
        type=str,
        default=None,
        help="Generate report from latest metrics and exit"
    )
    parser.add_argument(
        "--input",
        type=str,
        default=None,
        help="Input JSONL file for report generation"
    )
    
    args = parser.parse_args()
    
    daemon = MetricsCollectionDaemon(args.config)
    
    if args.report:
        # Generate report and exit
        daemon.generate_report(args.input, args.report)
    else:
        # Run collection daemon
        daemon.run(args.duration)


if __name__ == "__main__":
    main()
