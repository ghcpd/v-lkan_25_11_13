@echo off
rem Demo end-to-end: setup, collect metrics briefly, generate report, run tests
python -m venv venv
call venv\Scripts\activate
pip install -r requirements.txt
rd /s /q data 2>nul || exit /b 0
mkdir data
python -u collector.py --config config.json --duration 8
python reporter.py --config config.json --window 60 --out sample_report.json
call run_tests.bat
echo End-to-end demo completed. Report: sample_report.json, test report: test_report_template.json
