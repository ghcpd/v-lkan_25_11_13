"""
Storage module for JSON/JSONL metric data.
Handles file operations, rotation, and data persistence.
"""

import json
import os
from pathlib import Path
from typing import Dict, Any, List
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class StorageManager:
    """Manages JSONL storage with file rotation."""

    def __init__(self, output_dir: str = "data", max_file_size: int = 10 * 1024 * 1024):
        """
        Initialize storage manager.
        
        Args:
            output_dir: Directory to store metric files.
            max_file_size: Maximum file size before rotation (default 10MB).
        """
        self.output_dir = Path(output_dir)
        self.max_file_size = max_file_size
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.current_file = None
        self._ensure_current_file()

    def _get_filename(self) -> str:
        """Generate timestamped filename."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return f"metrics_{timestamp}.jsonl"

    def _ensure_current_file(self) -> None:
        """Ensure a current file exists."""
        if self.current_file is None:
            self.current_file = self.output_dir / self._get_filename()

    def _check_rotation(self) -> None:
        """Check if file needs rotation based on size."""
        if self.current_file.exists():
            file_size = self.current_file.stat().st_size
            if file_size >= self.max_file_size:
                self.current_file = self.output_dir / self._get_filename()
                logger.info(f"File rotated. New file: {self.current_file.name}")

    def write_metric(self, metric: Dict[str, Any]) -> bool:
        """
        Write a single metric record to JSONL file.
        
        Args:
            metric: Metric dictionary to write.
            
        Returns:
            True if successful, False otherwise.
        """
        try:
            self._check_rotation()
            
            with open(self.current_file, 'a') as f:
                json.dump(metric, f)
                f.write('\n')
            
            return True
        except Exception as e:
            logger.error(f"Error writing metric: {e}")
            return False

    def write_metrics_batch(self, metrics: List[Dict[str, Any]]) -> int:
        """
        Write multiple metric records.
        
        Args:
            metrics: List of metric dictionaries.
            
        Returns:
            Number of successfully written records.
        """
        success_count = 0
        for metric in metrics:
            if self.write_metric(metric):
                success_count += 1
        
        return success_count

    def read_jsonl(self, filepath: str) -> List[Dict[str, Any]]:
        """
        Read JSONL file and return records.
        
        Args:
            filepath: Path to JSONL file.
            
        Returns:
            List of records from the file.
        """
        records = []
        try:
            with open(filepath, 'r') as f:
                for line in f:
                    if line.strip():
                        records.append(json.loads(line))
        except Exception as e:
            logger.error(f"Error reading JSONL file {filepath}: {e}")
        
        return records

    def get_latest_file(self) -> str:
        """
        Get the latest metrics file path.
        
        Returns:
            Path to the latest metrics file.
        """
        return str(self.current_file)

    def list_files(self) -> List[str]:
        """
        List all metric files in the output directory.
        
        Returns:
            List of file paths.
        """
        return sorted([str(f) for f in self.output_dir.glob("metrics_*.jsonl")])
