@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  py -3.12 -m venv .venv || python -m venv .venv || goto fail
)
set "PY=.venv\Scripts\python.exe"
"%PY%" -c "import sys,tkinter;assert sys.version_info >= (3,11)" || goto fail
fc /b requirements.txt .venv\installed.txt >nul 2>&1
if errorlevel 1 (
  "%PY%" -m pip install -r requirements.txt || goto fail
  copy /y requirements.txt .venv\installed.txt >nul
)
"%PY%" src\app.py || goto fail
exit /b 0
:fail
echo Setup or launch failed. Check Python 3.12 with Tk and README.md.
pause
exit /b 1
