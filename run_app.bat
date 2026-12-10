@echo off
title MotoCheck
cd /d "%~dp0"
if not exist ".venv\Scripts\activate.bat" (
  echo Please double-click setup.bat first.
  pause
  exit /b 1
)
call ".venv\Scripts\activate.bat"
flet run
pause
