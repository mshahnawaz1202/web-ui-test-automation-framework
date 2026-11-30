<#
.SYNOPSIS
Local-only environment setup for the Web UI Test Automation Framework.

Run from PowerShell:
    powershell -ExecutionPolicy Bypass -File .\setup_environment.ps1

This file is intentionally NOT tracked by Git (see .git/info/exclude).
#>

$ErrorActionPreference = "Stop"
Set-Location -Path $PSScriptRoot

$venvPython = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"

if (-not (Test-Path $venvPython)) {
    Write-Host "[1/6] Creating Python 3.12 virtual environment (.venv)..." -ForegroundColor Cyan
    py -3.12 -m venv .venv
} else {
    Write-Host "[1/6] Reusing existing .venv" -ForegroundColor Cyan
}

Write-Host "[2/6] Upgrading pip..." -ForegroundColor Cyan
& $venvPython -m pip install --upgrade pip

Write-Host "[3/6] Installing application and test dependencies..." -ForegroundColor Cyan
& $venvPython -m pip install -r requirements.txt -r requirements-test.txt

Write-Host "[4/6] Installing Playwright browsers (Chromium, Firefox, WebKit)..." -ForegroundColor Cyan
& $venvPython -m playwright install chromium firefox webkit

Write-Host "[5/6] Running Django checks and migrations..." -ForegroundColor Cyan
& $venvPython manage.py check
& $venvPython manage.py migrate --noinput

Write-Host "[6/6] Preparing local artifact folders..." -ForegroundColor Cyan
New-Item -ItemType Directory -Force -Path "allure-results", "reports" | Out-Null

Write-Host ""
Write-Host "Environment setup complete." -ForegroundColor Green
Write-Host "Run tests:  & .\.venv\Scripts\python.exe -m pytest" -ForegroundColor Green
Write-Host "Allure HTML report: allure-report.html (double-click)" -ForegroundColor Green
