@echo off
REM Run metrics collection daemon
REM Usage: run_metrics.bat [duration_seconds]

setlocal enabledelayedexpansion

set DURATION=%1
if "!DURATION!"=="" set DURATION=300

REM Check if venv exists, if not activate it
if exist "venv\Scripts\activate.bat" (
    call venv\Scripts\activate.bat
)

echo Starting metrics collection daemon...
echo Collection interval: 5 seconds ^(from config.json^)
echo Duration: %DURATION% seconds
echo.

python run_metrics.py --duration %DURATION%

echo.
echo Metrics collection completed.
echo Check the 'data' directory for collected metrics in JSONL format.
