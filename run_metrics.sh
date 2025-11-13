#!/usr/bin/env sh
# Run metrics collector for a specific duration
CONFIG=${1:-config.json}
DURATION=${2:-60}
python -u run_metrics.py --config "$CONFIG" --duration "$DURATION"
