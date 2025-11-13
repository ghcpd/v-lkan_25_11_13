"""
Report generation module for metric analysis.
Generates aggregated statistics from collected metrics.
"""

import json
from typing import Dict, Any, List
from datetime import datetime
from pathlib import Path
import logging
import statistics

logger = logging.getLogger(__name__)


class ReportGenerator:
    """Generates reports from collected metrics."""

    def __init__(self):
        """Initialize report generator."""
        pass

    def aggregate_metrics(self, metrics: List[Dict[str, Any]], 
                         window_minutes: int = 5) -> Dict[str, Any]:
        """
        Aggregate metrics over a time window.
        
        Args:
            metrics: List of metric records.
            window_minutes: Time window for aggregation in minutes.
            
        Returns:
            Aggregated statistics.
        """
        if not metrics:
            return self._empty_report()

        try:
            cpu_totals = [m['cpu']['total'] for m in metrics if 'cpu' in m]
            memory_used = [m['memory']['used'] for m in metrics if 'memory' in m]
            memory_available = [m['memory']['available'] for m in metrics if 'memory' in m]
            
            report = {
                "generated_at": datetime.now().isoformat(),
                "record_count": len(metrics),
                "window_minutes": window_minutes,
                "cpu": self._aggregate_cpu(metrics),
                "memory": self._aggregate_memory(metrics),
                "disk": self._aggregate_disk(metrics),
                "network": self._aggregate_network(metrics)
            }
            
            return report
        except Exception as e:
            logger.error(f"Error aggregating metrics: {e}")
            return self._empty_report()

    def _aggregate_cpu(self, metrics: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Aggregate CPU metrics."""
        cpu_totals = [m['cpu']['total'] for m in metrics if 'cpu' in m and 'total' in m['cpu']]
        
        if not cpu_totals:
            return {"avg": 0.0, "min": 0.0, "max": 0.0}
        
        return {
            "avg": round(statistics.mean(cpu_totals), 2),
            "min": round(min(cpu_totals), 2),
            "max": round(max(cpu_totals), 2)
        }

    def _aggregate_memory(self, metrics: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Aggregate memory metrics."""
        memory_used = [m['memory']['used'] for m in metrics if 'memory' in m and 'used' in m['memory']]
        memory_available = [m['memory']['available'] for m in metrics if 'memory' in m and 'available' in m['memory']]
        
        return {
            "avg_used": round(statistics.mean(memory_used), 0) if memory_used else 0,
            "max_used": max(memory_used) if memory_used else 0,
            "min_available": min(memory_available) if memory_available else 0,
            "avg_available": round(statistics.mean(memory_available), 0) if memory_available else 0
        }

    def _aggregate_disk(self, metrics: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Aggregate disk metrics."""
        disk_agg = {}
        
        for metric in metrics:
            if 'disk' in metric:
                for device, stats in metric['disk'].items():
                    if device not in disk_agg:
                        disk_agg[device] = []
                    disk_agg[device].append(stats)
        
        result = {}
        for device, stats_list in disk_agg.items():
            used_values = [s['used'] for s in stats_list if 'used' in s]
            free_values = [s['free'] for s in stats_list if 'free' in s]
            
            result[device] = {
                "avg_used": round(statistics.mean(used_values), 0) if used_values else 0,
                "avg_free": round(statistics.mean(free_values), 0) if free_values else 0
            }
        
        return result

    def _aggregate_network(self, metrics: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Aggregate network metrics."""
        if not metrics or 'network' not in metrics[0]:
            return {}
        
        first_metric = metrics[0]['network']
        last_metric = metrics[-1]['network']
        
        network_agg = {}
        
        for interface in first_metric.keys():
            if interface in last_metric:
                sent_diff = last_metric[interface]['bytes_sent'] - first_metric[interface]['bytes_sent']
                recv_diff = last_metric[interface]['bytes_recv'] - first_metric[interface]['bytes_recv']
                
                network_agg[interface] = {
                    "bytes_sent": max(0, sent_diff),
                    "bytes_recv": max(0, recv_diff)
                }
        
        return network_agg

    def _empty_report(self) -> Dict[str, Any]:
        """Return empty report structure."""
        return {
            "generated_at": datetime.now().isoformat(),
            "record_count": 0,
            "window_minutes": 0,
            "cpu": {"avg": 0.0, "min": 0.0, "max": 0.0},
            "memory": {"avg_used": 0, "max_used": 0, "min_available": 0, "avg_available": 0},
            "disk": {},
            "network": {}
        }

    def generate_report(self, metrics: List[Dict[str, Any]], 
                       output_file: str = "report.json") -> bool:
        """
        Generate and save a report.
        
        Args:
            metrics: List of metric records.
            output_file: Output file path.
            
        Returns:
            True if successful, False otherwise.
        """
        try:
            report = self.aggregate_metrics(metrics)
            
            with open(output_file, 'w') as f:
                json.dump(report, f, indent=2)
            
            logger.info(f"Report generated: {output_file}")
            return True
        except Exception as e:
            logger.error(f"Error generating report: {e}")
            return False
