@echo off
title MotoCheck - Setup
cd /d "%~dp0"
echo ============================================
echo   MotoCheck setup - please wait 5-10 minutes
echo ============================================
where python >nul 2>nul
if errorlevel 1 (
  echo Python was not found. Install Python 3.13 from the Microsoft Store first.
  pause
  exit /b 1
)
python --version
if not exist ".venv\Scripts\python.exe" (
  echo Creating virtual environment...
  python -m venv .venv
)
call ".venv\Scripts\activate.bat"
echo Installing packages: flet, certifi, pytest ...
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
if errorlevel 1 (
  echo.
  echo Package install failed. Check your internet and run setup.bat again.
  pause
  exit /b 1
)
echo.
echo Running tests...
python -m pytest -q
echo.
echo ============================================
echo   Setup complete!
echo   Double-click run_app.bat to open MotoCheck.
echo ============================================
pause
