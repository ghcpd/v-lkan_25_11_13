@echo off
REM Setup script for Windows development environment
REM Installs dependencies and prepares the workspace

setlocal enabledelayedexpansion

echo System Metrics Collection Framework - Setup Script
echo ==================================================

REM Check Python version
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH.
    echo Please install Python 3.8 or higher and add it to your PATH.
    exit /b 1
)

for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo Found Python version: %PYTHON_VERSION%

REM Create virtual environment
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
) else (
    echo Virtual environment already exists.
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Upgrade pip
echo Upgrading pip...
python -m pip install --upgrade pip setuptools wheel

REM Install dependencies
echo Installing dependencies...
pip install -r requirements.txt

REM Create data directory if it doesn't exist
if not exist "data" (
    mkdir data
    echo Created data directory.
)

echo.
echo Setup complete!
echo To activate the virtual environment, run:
echo   venv\Scripts\activate.bat
echo.
echo To start metrics collection, run:
echo   python run_metrics.py
echo.
echo To run tests, run:
echo   pytest tests\ -v
