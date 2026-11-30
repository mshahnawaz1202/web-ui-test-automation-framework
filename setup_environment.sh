#!/usr/bin/env bash
# Local-only environment setup for the Web UI Test Automation Framework.
# Not tracked by Git (see .git/info/exclude).
set -euo pipefail

cd "$(dirname "$0")"

PYTHON_BIN="${PYTHON_BIN:-python3.12}"

if [ ! -x ".venv/bin/python" ]; then
  echo "[1/6] Creating Python virtual environment (.venv)..."
  "$PYTHON_BIN" -m venv .venv
else
  echo "[1/6] Reusing existing .venv"
fi

# shellcheck disable=SC1091
source .venv/bin/activate

echo "[2/6] Upgrading pip..."
python -m pip install --upgrade pip

echo "[3/6] Installing application and test dependencies..."
python -m pip install -r requirements.txt -r requirements-test.txt

echo "[4/6] Installing Playwright browsers (Chromium, Firefox, WebKit)..."
python -m playwright install chromium firefox webkit

echo "[5/6] Running Django checks and migrations..."
python manage.py check
python manage.py migrate --noinput

echo "[6/6] Preparing local artifact folders..."
mkdir -p allure-results reports

echo ""
echo "Environment setup complete."
echo "Run tests:  .venv/bin/python -m pytest"
echo "Allure HTML report: allure-report.html (open in a browser)"
