@echo off
echo ========================================================
echo        Starting Jivahar Food Donation Platform
echo ========================================================
echo.

set "PY_EXE="

rem 1. Check Python 3.13 in Local AppData
if exist "%LOCALAPPDATA%\Programs\Python\Python313\python.exe" (
    set "PY_EXE=%LOCALAPPDATA%\Programs\Python\Python313\python.exe"
)

rem 2. Fallback to standard python in PATH if found
if "%PY_EXE%"=="" (
    where python >nul 2>nul
    if %errorlevel% equ 0 (
        set "PY_EXE=python"
    )
)

if "%PY_EXE%"=="" (
    echo [ERROR] Python executable not found!
    pause
    exit /b 1
)

echo Using Python: %PY_EXE%
echo Starting server at http://localhost:5000
echo Press Ctrl+C in this window to stop the server.
echo.

"%PY_EXE%" app.py
pause

