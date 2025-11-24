# Viewing Backend Logs

## Option 1: View Log File (Recommended)

Logs are automatically saved to `backend/logs/backend_YYYYMMDD.log`

### View last 50 lines:
```powershell
cd backend
.\view_logs.ps1
```

### View and follow logs in real-time (like `tail -f`):
```powershell
cd backend
.\view_logs.ps1 -Follow
```

### View specific number of lines:
```powershell
cd backend
.\view_logs.ps1 -Lines 100
```

## Option 2: Start Backend with Visible Console

Run the backend in the foreground to see logs in real-time:

```powershell
cd backend
.\start_backend.ps1
```

Or manually:
```powershell
cd backend
.\venv\Scripts\Activate.ps1
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

## Option 3: View Log File Directly

Navigate to `backend/logs/` and open the latest log file:
- Windows: `notepad backend\logs\backend_YYYYMMDD.log`
- Or use any text editor

## Log File Location

- **Directory**: `backend/logs/`
- **Filename format**: `backend_YYYYMMDD.log` (one file per day)
- **Example**: `backend_20241124.log`

## What Gets Logged

- All API requests (upload, process, measure)
- Errors and exceptions with stack traces
- File operations
- Processing status
- Server startup/shutdown

## Quick Commands

```powershell
# View latest log
Get-Content backend\logs\backend_*.log -Tail 50

# Follow logs in real-time
Get-Content backend\logs\backend_*.log -Wait -Tail 20

# Search for errors
Select-String -Path backend\logs\backend_*.log -Pattern "ERROR"
```

