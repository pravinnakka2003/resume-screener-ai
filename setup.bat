@echo off
title AeroScreen AI Setup
echo ========================================================
echo   Setting up AeroScreen AI Environment
echo ========================================================
echo.

:: Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not in system PATH.
    echo Please install Python 3.10+ and try again.
    goto end
)

echo [1/4] Creating virtual environment (.venv)...
python -m venv .venv
if %errorlevel% neq 0 (
    echo [ERROR] Failed to create virtual environment.
    goto end
)

echo.
echo [2/4] Installing dependencies from requirements.txt...
.venv\Scripts\pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo [ERROR] Failed to install dependencies.
    goto end
)

echo.
echo [3/4] Downloading SpaCy NLP model (en_core_web_sm)...
.venv\Scripts\python -m spacy download en_core_web_sm
if %errorlevel% neq 0 (
    echo [ERROR] Failed to download SpaCy model.
    goto end
)

echo.
echo [4/4] Generating mock resumes for testing...
.venv\Scripts\python backend/tests/generate_mock_resumes.py
if %errorlevel% neq 0 (
    echo [WARNING] Failed to generate mock resumes.
)

echo.
echo ========================================================
echo   Setup completed successfully!
echo   Run double-click 'run.bat' to start the application.
echo ========================================================
:end
pause
