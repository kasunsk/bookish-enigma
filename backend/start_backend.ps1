# PowerShell script to start backend with visible logs
$scriptPath = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $scriptPath

Write-Host "Starting backend server..." -ForegroundColor Green
Write-Host "Logs will be saved to: logs\backend_YYYYMMDD.log" -ForegroundColor Gray
Write-Host "Press Ctrl+C to stop the server" -ForegroundColor Yellow
Write-Host ""

# Activate virtual environment
if (Test-Path "venv\Scripts\Activate.ps1") {
    & .\venv\Scripts\Activate.ps1
}

# Start uvicorn with visible console output
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000

