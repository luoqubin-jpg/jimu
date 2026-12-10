@echo off
setlocal
chcp 65001 >nul
where python.exe >nul 2>&1
if not errorlevel 1 (
    python.exe -X utf8 "%~dp0catalog.py" menu
    exit /b
)
where py.exe >nul 2>&1
if not errorlevel 1 (
    py.exe -3 -X utf8 "%~dp0catalog.py" menu
    exit /b
)
echo Python 3.10 or later is required.
pause
