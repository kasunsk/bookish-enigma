# PowerShell script to view backend logs in real-time
param(
    [switch]$Follow,
    [int]$Lines = 50
)

$logDir = Join-Path $PSScriptRoot "logs"
$latestLog = Get-ChildItem -Path $logDir -Filter "backend_*.log" | Sort-Object LastWriteTime -Descending | Select-Object -First 1

if ($null -eq $latestLog) {
    Write-Host "No log files found in $logDir" -ForegroundColor Yellow
    Write-Host "Logs will be created when the backend starts." -ForegroundColor Gray
    exit
}

Write-Host "Viewing log file: $($latestLog.Name)" -ForegroundColor Green
Write-Host "=" * 60 -ForegroundColor Gray

if ($Follow) {
    # Follow mode (like tail -f)
    Get-Content -Path $latestLog.FullName -Wait -Tail $Lines
} else {
    # Show last N lines
    Get-Content -Path $latestLog.FullName -Tail $Lines
}

