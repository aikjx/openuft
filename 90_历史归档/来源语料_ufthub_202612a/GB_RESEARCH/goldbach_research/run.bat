@echo off
cd /d "%~dp0"
python src\verify.py %* || exit /b 1
python src\audit_preprint.py || exit /b 1
python src\test_verify.py || exit /b 1
