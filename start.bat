@echo off
title ABC Bank Enterprise - Launcher
color 0B
echo.
echo  =====================================================
echo   ABC BANK - AUTONOMOUS MULTI-AGENT ENGINE
echo   Starting Full Application Stack...
echo  =====================================================
echo.

:: Set project root as PYTHONPATH so imports resolve correctly
set "ROOT=%~dp0"
set "PYTHONPATH=%ROOT%"

:: ─────────────────────────────────────────────
:: Window 1: FastAPI Backend REST API (Port 8000)
:: ─────────────────────────────────────────────
echo  [1/3] Launching FastAPI Backend API Server on http://127.0.0.1:8000 ...
start "ABC Bank - FastAPI Backend (Port 8000)" cmd /k "cd /d "%ROOT%" && set PYTHONPATH=%ROOT% && python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload"

timeout /t 3 /nobreak >nul

:: ─────────────────────────────────────────────
:: Window 2: MCP Standalone HTTP/SSE Server (Port 8001)
:: ─────────────────────────────────────────────
echo  [2/3] Launching MCP HTTP/SSE Server on http://127.0.0.1:8001 ...
start "ABC Bank - MCP Server (Port 8001)" cmd /k "cd /d "%ROOT%" && set PYTHONPATH=%ROOT% && python -m backend.app.mcp.server"

timeout /t 3 /nobreak >nul

:: ─────────────────────────────────────────────
:: Window 3: React Frontend Dev Server (Port 3000)
:: ─────────────────────────────────────────────
echo  [3/3] Launching React Frontend on http://localhost:3000 ...
start "ABC Bank - React Frontend (Port 3000)" cmd /k "cd /d "%ROOT%frontend" && npm run dev"

:: ─────────────────────────────────────────────
:: Wait and open browser
:: ─────────────────────────────────────────────
echo.
echo  Waiting 5 seconds for services to initialize...
timeout /t 5 /nobreak >nul

echo.
echo  Opening ABC Bank Dashboard in browser...
start "" "http://localhost:3000"

echo.
echo  =====================================================
echo   ALL SERVICES LAUNCHED
echo.
echo   Frontend     :  http://localhost:3000
echo   FastAPI API  :  http://127.0.0.1:8000
echo   API Docs     :  http://127.0.0.1:8000/docs
echo   MCP Server   :  http://127.0.0.1:8001
echo.
echo   Admin Login  :  admin@abcbank.com / admin123
echo   Customer     :  customer@abcbank.com / customer123
echo  =====================================================
echo.
echo  Close the individual terminal windows to stop each service.
echo  Press any key to exit this launcher...
pause >nul
