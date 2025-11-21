@echo off
echo ========================================
echo   Fraud Detection System - Starting
echo ========================================
echo.

cd /d "%~dp0"

echo [1/2] Starting API Server...
start "Fraud Detection API" cmd /k "py -m uvicorn api:app --reload --host 0.0.0.0 --port 8000"
timeout /t 3 /nobreak >nul

echo [2/2] Starting Dashboard...
start "Fraud Detection Dashboard" cmd /k "py -m streamlit run dashboard.py --server.port 8501"

echo.
echo ========================================
echo   Servers Started!
echo ========================================
echo.
echo API Server:    http://localhost:8000
echo API Docs:      http://localhost:8000/docs
echo Dashboard:    http://localhost:8501
echo.
echo Press any key to exit...
pause >nul

