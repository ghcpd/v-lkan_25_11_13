#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
python collector.py --config config.json
