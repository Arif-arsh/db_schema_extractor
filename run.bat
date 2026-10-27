@echo off
setlocal
cd /d "%~dp0"
title Database Schema Documentation Generator

echo ===========================================================================
echo   Starting Database Schema Documentation Suite...
echo ===========================================================================

:: Check if Python is available in PATH
where python >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [ERROR] Python is not installed or not found in system PATH.
    echo Please download and install Python from: https://www.python.org/downloads/
    echo (IMPORTANT: Check the box "Add Python to PATH" during installation)
    echo.
    pause
    exit /b 1
)

:: Run script (passes any arguments through, or starts interactive wizard)
python generate_schema_excel.py %*

echo.
pause
