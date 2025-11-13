#!/usr/bin/env bash
set -e
python -m venv venv
source venv/bin/activate || true
pip install --upgrade pip
pip install -r requirements.txt

echo "Environment setup complete. Activate with: source venv/bin/activate"