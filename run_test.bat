@echo off
REM End-to-end test and demo script
REM Runs automated tests, collects metrics, and generates reports

setlocal enabledelayedexpansion

echo System Metrics Collection Framework - Test ^& Demo
echo ==================================================
echo.

REM Check for virtual environment
if not exist "venv" (
    echo Virtual environment not found. Running setup...
    call setup.bat
)

REM Activate virtual environment
call venv\Scripts\activate.bat

echo Running automated tests...
echo ==========================
python -m pytest tests\ -v --tb=short --cov=src --cov-report=term-missing

echo.
echo Tests completed.
echo.

REM Collect sample metrics
echo Collecting sample metrics (30 seconds)...
echo ==========================================
python run_metrics.py --duration 30

echo.
echo Metrics collection completed.
echo.

REM Generate report
echo Generating metrics report...
echo ============================
for /f "tokens=*" %%i in ('dir /b /o-d data\metrics_*.jsonl 2^>nul ^| findstr /r "^metrics_" ^| call set LATEST_FILE=%%i') do (
    set LATEST_FILE=%%i
)

if defined LATEST_FILE (
    python run_metrics.py --report data\report.json --input data\!LATEST_FILE!
    
    if exist "data\report.json" (
        echo.
        echo Report generated successfully: data\report.json
        echo.
        echo Report summary:
        python -c "import json; f = open('data/report.json'); d = json.load(f); print(f'  Records analyzed: {d[\"record_count\"]}'); print(f'  Generated at: {d[\"generated_at\"]}'); print(f'  CPU avg: {d[\"cpu\"][\"avg\"]}%%'); print(f'  Memory avg used: {d[\"memory\"][\"avg_used\"]} bytes')"
    )
) else (
    echo No metrics files found in data directory.
)

echo.
echo Demo completed!
echo.
echo To see all files created:
echo   dir data\
echo.
echo To inspect metrics in JSONL format:
echo   type data\metrics_*.jsonl
echo.
