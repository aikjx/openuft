@echo off
setlocal
cd /d "%~dp0"
if not exist results mkdir results
if not exist build mkdir build
set LIMIT=%~1
if "%LIMIT%"=="" set LIMIT=1000000
g++ -std=c++17 -O3 -Wall -Wextra -pedantic src\verify.cpp -o build\verify.exe
if errorlevel 1 exit /b 1
build\verify.exe %LIMIT% results
if errorlevel 1 exit /b 1
python src\audit.py results
if errorlevel 1 exit /b 1
