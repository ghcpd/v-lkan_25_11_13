#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
python collector.py --config config.json --iterations 3
./run_tests.sh
python reporter.py --config config.json
