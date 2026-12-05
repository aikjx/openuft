@echo off
setlocal
cd /d "%~dp0"
set PYTHONPATH=src
python scripts\run_all.py
if errorlevel 1 (
  echo Validation FAILED
  exit /b 1
)
echo Validation PASSED
endlocal
