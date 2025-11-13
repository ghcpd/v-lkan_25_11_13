"""
System metrics collector module.
Collects CPU, memory, disk, and network metrics using psutil.
"""

import psutil
import json
import time
from typing import Dict, Any, List
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class MetricsCollector:
    """Collects system metrics."""

    def __init__(self):
        """Initialize the metrics collector."""
        self.last_network_stats = None

    def get_cpu_metrics(self) -> Dict[str, Any]:
        """
        Collect CPU metrics.
        
        Returns:
            Dict with total CPU usage and per-core usage.
        """
        try:
            total_cpu = psutil.cpu_percent(interval=1)
            per_core_cpu = psutil.cpu_percent(percpu=True, interval=1)
            
            return {
                "total": round(total_cpu, 2),
                "per_core": [round(core, 2) for core in per_core_cpu]
            }
        except Exception as e:
            logger.error(f"Error collecting CPU metrics: {e}")
            return {"total": 0.0, "per_core": []}

    def get_memory_metrics(self) -> Dict[str, Any]:
        """
        Collect memory metrics.
        
        Returns:
            Dict with total, used, free, and available memory in bytes.
        """
        try:
            memory = psutil.virtual_memory()
            return {
                "total": memory.total,
                "used": memory.used,
                "free": memory.free,
                "available": memory.available
            }
        except Exception as e:
            logger.error(f"Error collecting memory metrics: {e}")
            return {"total": 0, "used": 0, "free": 0, "available": 0}

    def get_disk_metrics(self) -> Dict[str, Dict[str, int]]:
        """
        Collect disk metrics per partition.
        
        Returns:
            Dict with disk usage per partition.
        """
        try:
            disk_metrics = {}
            partitions = psutil.disk_partitions()
            
            for partition in partitions:
                try:
                    usage = psutil.disk_usage(partition.mountpoint)
                    disk_metrics[partition.device] = {
                        "total": usage.total,
                        "used": usage.used,
                        "free": usage.free
                    }
                except PermissionError:
                    logger.debug(f"Permission denied for partition {partition.device}")
                except Exception as e:
                    logger.debug(f"Error collecting disk metrics for {partition.device}: {e}")
            
            return disk_metrics
        except Exception as e:
            logger.error(f"Error collecting disk metrics: {e}")
            return {}

    def get_network_metrics(self) -> Dict[str, Dict[str, int]]:
        """
        Collect network metrics per interface.
        
        Returns:
            Dict with bytes sent and received per network interface.
        """
        try:
            network_metrics = {}
            net_io = psutil.net_io_counters(pernic=True)
            
            for interface, stats in net_io.items():
                network_metrics[interface] = {
                    "bytes_sent": stats.bytes_sent,
                    "bytes_recv": stats.bytes_recv
                }
            
            return network_metrics
        except Exception as e:
            logger.error(f"Error collecting network metrics: {e}")
            return {}

    def collect(self) -> Dict[str, Any]:
        """
        Collect all system metrics.
        
        Returns:
            Dict with timestamp and all collected metrics.
        """
        timestamp = int(time.time())
        
        metrics = {
            "timestamp": timestamp,
            "cpu": self.get_cpu_metrics(),
            "memory": self.get_memory_metrics(),
            "disk": self.get_disk_metrics(),
            "network": self.get_network_metrics()
        }
        
        return metrics
