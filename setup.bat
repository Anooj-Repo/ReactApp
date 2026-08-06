@echo off
title ABC Bank Enterprise - Setup
color 0B
echo.
echo  =====================================================
echo   ABC BANK - AUTONOMOUS MULTI-AGENT ENGINE
echo   Environment Setup Script
echo  =====================================================
echo.

:: ─────────────────────────────────────────────
:: Step 1: Check Python
:: ─────────────────────────────────────────────
echo [1/5] Checking Python installation...
python --version >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo  [ERROR] Python not found. Please install Python 3.10+ and add it to PATH.
    pause
    exit /b 1
)
for /f "tokens=*" %%v in ('python --version') do echo  Found: %%v

:: ─────────────────────────────────────────────
:: Step 2: Check Node.js
:: ─────────────────────────────────────────────
echo.
echo [2/5] Checking Node.js installation...
node --version >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo  [ERROR] Node.js not found. Please install Node.js 18+ from https://nodejs.org
    pause
    exit /b 1
)
for /f "tokens=*" %%v in ('node --version') do echo  Found Node: %%v
for /f "tokens=*" %%v in ('npm --version') do echo  Found npm : %%v

:: ─────────────────────────────────────────────
:: Step 3: Install Python Backend Dependencies
:: ─────────────────────────────────────────────
echo.
echo [3/5] Installing Python backend dependencies...
echo  Working directory: %~dp0backend
pip install -r "%~dp0backend\requirements.txt"
if %ERRORLEVEL% NEQ 0 (
    echo  [ERROR] pip install failed. Check your requirements.txt or internet connection.
    pause
    exit /b 1
)
echo  [OK] Python dependencies installed.

:: ─────────────────────────────────────────────
:: Step 4: Install Frontend npm Dependencies
:: ─────────────────────────────────────────────
echo.
echo [4/5] Installing React frontend dependencies...
echo  Working directory: %~dp0frontend
cd /d "%~dp0frontend"
npm install
if %ERRORLEVEL% NEQ 0 (
    echo  [ERROR] npm install failed. Check your internet connection.
    pause
    exit /b 1
)
echo  [OK] Frontend npm dependencies installed.

:: ─────────────────────────────────────────────
:: Step 5: Seed Database & RAG Vector Store
:: ─────────────────────────────────────────────
echo.
echo [5/5] Seeding database and RAG knowledge vector store...
cd /d "%~dp0"
set PYTHONPATH=%~dp0
python -m backend.app.db.seed_data
if %ERRORLEVEL% NEQ 0 (
    echo  [WARNING] Seed data script returned non-zero. DB may already be seeded. Continuing...
)
echo  [OK] Database and vector store ready.

:: ─────────────────────────────────────────────
:: Done
:: ─────────────────────────────────────────────
echo.
echo  =====================================================
echo   SETUP COMPLETE
echo   Run start.bat to launch the full application stack
echo  =====================================================
echo.
pause
