#!/usr/bin/env sh
# End-to-end demo: start metrics = collect for 15s, run reporter, run tests
CONFIG=${1:-config.json}
DURATION=${2:-15}
python -u run_metrics.py --config "$CONFIG" --duration "$DURATION"
python -u reporter.py metrics.jsonl --start-ts 0 --end-ts 9999999999 > summary.json
python -u run_tests.py
echo "Summary written to summary.json and tests executed."
