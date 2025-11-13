#!/usr/bin/env sh
# Simple setup script to create or reuse a Python venv and install requirements
VENV_DIR=${1:-venv}
python -m venv "$VENV_DIR"
# Activate venv in script if possible
# shellcheck disable=SC1091
. "$VENV_DIR/bin/activate" 2>/dev/null || true
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

echo "Created venv at $VENV_DIR and installed requirements."
