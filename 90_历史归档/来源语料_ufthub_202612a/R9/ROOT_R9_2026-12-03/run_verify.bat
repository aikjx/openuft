@echo off
cd /d "%~dp0"
python code\verify.py
exit /b %ERRORLEVEL%
