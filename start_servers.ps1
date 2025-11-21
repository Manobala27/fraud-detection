# Fraud Detection System - Server Startup Script
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Fraud Detection System - Starting" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

$scriptPath = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $scriptPath

# Check if Python is available
try {
    $pythonVersion = py --version
    Write-Host "✓ Python found: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ Python not found. Please install Python 3.8+" -ForegroundColor Red
    exit 1
}

# Check if database exists
if (-not (Test-Path "fraud_detection.db")) {
    Write-Host "⚠ Database not found. Generating data..." -ForegroundColor Yellow
    py data_generator.py
}

# Check if model exists
if (-not (Test-Path "fraud_detection_model.pkl")) {
    Write-Host "⚠ Model not found. Training model..." -ForegroundColor Yellow
    py ml_model.py
}

Write-Host ""
Write-Host "[1/2] Starting API Server..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$scriptPath'; Write-Host '🚀 Fraud Detection API Server' -ForegroundColor Green; Write-Host 'Running on http://localhost:8000' -ForegroundColor Cyan; Write-Host 'Press Ctrl+C to stop' -ForegroundColor Yellow; py -m uvicorn api:app --reload --host 0.0.0.0 --port 8000"

Start-Sleep -Seconds 3

Write-Host "[2/2] Starting Dashboard..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$scriptPath'; Write-Host '📊 Fraud Detection Dashboard' -ForegroundColor Green; Write-Host 'Running on http://localhost:8501' -ForegroundColor Cyan; Write-Host 'Press Ctrl+C to stop' -ForegroundColor Yellow; py -m streamlit run dashboard.py --server.port 8501"

Start-Sleep -Seconds 2

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  ✓ Servers Started Successfully!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "📍 Access Points:" -ForegroundColor White
Write-Host "   API Server:    http://localhost:8000" -ForegroundColor Cyan
Write-Host "   API Docs:      http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host "   Dashboard:    http://localhost:8501" -ForegroundColor Cyan
Write-Host ""
Write-Host "Tips:" -ForegroundColor White
Write-Host "   - The dashboard will open automatically in your browser" -ForegroundColor Gray
Write-Host "   - Close the PowerShell windows to stop the servers" -ForegroundColor Gray
Write-Host "   - API server supports hot-reload on code changes" -ForegroundColor Gray
Write-Host ""

# Try to open dashboard in browser
Start-Sleep -Seconds 5
Start-Process "http://localhost:8501"

Write-Host "✅ Dashboard opened in browser!" -ForegroundColor Green
Write-Host ""
Write-Host "Press any key to exit this window (servers will keep running)..." -ForegroundColor Yellow
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")

