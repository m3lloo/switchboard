@echo off
REM One-click dev: installs dependencies if needed, then starts the API and the frontend together.
cd /d "%~dp0"
if not exist frontend\node_modules (cd frontend && call npm install && cd ..)
python -m pip install -q -r backend\requirements.txt || exit /b 1
python backend\app.py --dev
