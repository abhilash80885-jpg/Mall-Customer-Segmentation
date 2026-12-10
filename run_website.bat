@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    echo Creating virtual environment...
    py -m venv .venv
)
echo Installing packages (first run can take a few minutes)...
".venv\Scripts\python.exe" -m pip install --upgrade pip
".venv\Scripts\python.exe" -m pip install -r requirements.txt
echo.
echo Starting website at http://127.0.0.1:5000
start "" http://127.0.0.1:5000
".venv\Scripts\python.exe" backend\app.py
pause
