@echo off
title Excel Presentation Player
echo.
echo  ========================================
echo   Excel Presentation Player
echo  ========================================
echo.

:: Locate Python — try common names
set PYTHON=
for %%p in (python python3) do (
    %%p --version >nul 2>&1 && set PYTHON=%%p
)

if "%PYTHON%"=="" (
    echo  ERROR: Python 3 not found on PATH.
    echo.
    echo  Install Python 3.10+ from https://www.python.org/downloads/
    echo  Make sure to tick "Add Python to PATH" during installation.
    echo.
    start https://www.python.org/downloads/
    pause
    exit /b 1
)

echo  Found: %PYTHON%
echo.

:: Install / upgrade dependencies silently
echo  Checking dependencies...
%PYTHON% -m pip install -q --upgrade pip
%PYTHON% -m pip install -q -r "%~dp0requirements.txt"
if %errorlevel% neq 0 (
    echo  Dependency install failed. Check your internet connection.
    pause
    exit /b 1
)

echo  Dependencies ready.
echo.
echo  Launching app — your browser will open automatically.
echo  Press Ctrl+C in this window to stop the server.
echo.
%PYTHON% -m streamlit run "%~dp0app.py" ^
    --server.headless false ^
    --browser.gatherUsageStats false ^
    --theme.primaryColor "#2563EB" ^
    --theme.backgroundColor "#FFFFFF" ^
    --theme.secondaryBackgroundColor "#F0F4FA" ^
    --theme.textColor "#0D2244" ^
    --theme.font "sans serif"
pause
