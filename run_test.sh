#!/bin/bash
# End-to-end test and demo script
# Runs automated tests, collects metrics, and generates reports

set -e

echo "System Metrics Collection Framework - Test & Demo"
echo "=================================================="
echo ""

# Check for virtual environment
if [ ! -d "venv" ]; then
    echo "Virtual environment not found. Running setup..."
    bash setup.sh
fi

# Activate virtual environment
source venv/bin/activate

echo "Running automated tests..."
echo "=========================="
python -m pytest tests/ -v --tb=short --cov=src --cov-report=term-missing

echo ""
echo "Tests completed."
echo ""

# Collect sample metrics
echo "Collecting sample metrics (30 seconds)..."
echo "==========================================="
python run_metrics.py --duration 30

echo ""
echo "Metrics collection completed."
echo ""

# Generate report
echo "Generating metrics report..."
echo "============================"
LATEST_FILE=$(ls -t data/metrics_*.jsonl 2>/dev/null | head -1)

if [ -n "$LATEST_FILE" ]; then
    python run_metrics.py --report data/report.json --input "$LATEST_FILE"
    
    if [ -f "data/report.json" ]; then
        echo ""
        echo "Report generated successfully: data/report.json"
        echo ""
        echo "Report summary:"
        python3 -c "import json; f = open('data/report.json'); d = json.load(f); print(f'  Records analyzed: {d[\"record_count\"]}'); print(f'  Generated at: {d[\"generated_at\"]}'); print(f'  CPU avg: {d[\"cpu\"][\"avg\"]}%'); print(f'  Memory avg used: {d[\"memory\"][\"avg_used\"]} bytes')"
    fi
else
    echo "No metrics files found in data directory."
fi

echo ""
echo "Demo completed!"
echo ""
echo "To see all files created:"
echo "  ls -la data/"
echo ""
echo "To inspect metrics in JSONL format:"
echo "  head -n 5 data/metrics_*.jsonl"
echo ""
