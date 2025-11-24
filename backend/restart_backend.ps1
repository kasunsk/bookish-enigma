# PowerShell script to fully restart the backend
Write-Host "Stopping backend processes..." -ForegroundColor Yellow

# Stop all Python processes related to this project
Get-Process python -ErrorAction SilentlyContinue | Where-Object { 
    $_.Path -like "*bookish-enigma*backend*" -or 
    $_.CommandLine -like "*uvicorn*" 
} | Stop-Process -Force -ErrorAction SilentlyContinue

Start-Sleep -Seconds 3

Write-Host "Clearing Python cache..." -ForegroundColor Yellow
Get-ChildItem -Path . -Recurse -Filter "__pycache__" -ErrorAction SilentlyContinue | Remove-Item -Recurse -Force -ErrorAction SilentlyContinue
Get-ChildItem -Path . -Recurse -Filter "*.pyc" -ErrorAction SilentlyContinue | Remove-Item -Force -ErrorAction SilentlyContinue

Write-Host "Starting backend server..." -ForegroundColor Green
$env:Path = ".\venv\Scripts;$env:Path"
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000

