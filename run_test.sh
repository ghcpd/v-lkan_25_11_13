#!/usr/bin/env bash
# Demo end-to-end: setup, collect metrics briefly, generate report, run tests
set -e

# Ensure deps are installed
if [ ! -d venv ]; then
  python -m venv venv
fi
source venv/bin/activate || true
pip install -r requirements.txt

# Ensure clean data dir
rm -rf data || true
mkdir -p data

# Run collector for a short duration (8s) to produce sample data
python -u collector.py --config config.json --duration 8

# Generate a report
python reporter.py --config config.json --window 60 --out sample_report.json

# Run tests and produce a JSON summary
bash run_tests.sh

echo "End-to-end demo completed. Report: sample_report.json, test report: test_report_template.json"
