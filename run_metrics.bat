@echo off
SET CONFIG=%1
IF "%CONFIG%"=="" SET CONFIG=config.json
SET DURATION=%2
IF "%DURATION%"=="" SET DURATION=60
python -u run_metrics.py --config "%CONFIG%" --duration "%DURATION%"
