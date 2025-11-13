@echo off
SET VENV_DIR=%1
IF "%VENV_DIR%"=="" SET VENV_DIR=venv
python -m venv "%VENV_DIR%"
call "%VENV_DIR%\Scripts\activate.bat"
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
ECHO Created venv at %VENV_DIR% and installed requirements.
