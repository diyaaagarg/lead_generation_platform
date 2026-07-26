Write-Host "Starting Lead Generation & Outreach Platform..." -ForegroundColor Green
Set-Location "$PSScriptRoot/backend"
python -m uvicorn app.main:app --host 127.0.0.1 --port 8005 --reload
