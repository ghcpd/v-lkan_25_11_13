#!/bin/bash
# Run metrics collection daemon
# Usage: ./run_metrics.sh [duration_seconds]

DURATION=${1:-300}  # Default 5 minutes

echo "Starting metrics collection daemon..."
echo "Collection interval: 5 seconds (from config.json)"
echo "Duration: $DURATION seconds"
echo ""

python3 run_metrics.py --duration $DURATION

echo ""
echo "Metrics collection completed."
echo "Check the 'data' directory for collected metrics in JSONL format."
