@echo off
title AeroScreen AI Runner
echo ========================================================
echo   Starting AeroScreen AI Server via Virtual Environment
echo ========================================================
echo.
.venv\Scripts\python -m uvicorn backend.app.main:app --reload
if %errorlevel% neq 0 (
    echo.
    echo [ERROR] Failed to start uvicorn. Please run setup.bat first.
)
pause
