# AcceptIQ v2.0 Production Launcher with Supabase Cloud
$ErrorActionPreference = "Continue"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$ProjectRoot = Split-Path -Parent $ScriptDir

$VenvPython = Join-Path $ProjectRoot ".venv\Scripts\python.exe"
if (-not (Test-Path $VenvPython)) {
    $VenvPython = "python"
}

# Set production environment explicitly
$env:ENV_FILE = ".env.production"
$env:FASTAPI_ENV = "production"
$env:PYTHONUNBUFFERED = "1"

Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "  AcceptIQ v2.0 - Production Cloud Launcher (Supabase)" -ForegroundColor Cyan
Write-Host "==========================================================" -ForegroundColor Cyan

# 1. Start ShopFlow Target Staging App (Port 4173)
Write-Host "[1/3] Starting ShopFlow Staging Target (http://127.0.0.1:4173)..." -ForegroundColor Yellow
Start-Process -FilePath $VenvPython -ArgumentList "-m uvicorn main:app --host 127.0.0.1 --port 4173" -WorkingDirectory (Join-Path $ProjectRoot "demo-app") -WindowStyle Minimized

# 2. Start AcceptIQ Backend Server (Port 8000)
Write-Host "[2/3] Starting AcceptIQ Backend (http://127.0.0.1:8000)..." -ForegroundColor Yellow
Start-Process -FilePath $VenvPython -ArgumentList "-m uvicorn app.main:app --host 127.0.0.1 --port 8000" -WorkingDirectory (Join-Path $ProjectRoot "backend") -WindowStyle Minimized

# 3. Start Durable Background Worker
Write-Host "[3/3] Starting Durable Outbox Worker..." -ForegroundColor Yellow
Start-Process -FilePath $VenvPython -ArgumentList "-m app.worker" -WorkingDirectory (Join-Path $ProjectRoot "backend") -WindowStyle Minimized

# Give servers 2 seconds to initialize sockets
Start-Sleep -Seconds 2

Write-Host "==========================================================" -ForegroundColor Green
Write-Host "  All services launched successfully!" -ForegroundColor Green
Write-Host "  AcceptIQ Web UI:    http://127.0.0.1:8000" -ForegroundColor White
Write-Host "  ShopFlow Target:    http://127.0.0.1:4173" -ForegroundColor White
Write-Host "==========================================================" -ForegroundColor Green

# 4. Open in Brave Browser
$BravePath = "$env:LOCALAPPDATA\BraveSoftware\Brave-Browser\Application\brave.exe"
if (Test-Path $BravePath) {
    Write-Host "Opening AcceptIQ in Brave browser..." -ForegroundColor Cyan
    Start-Process -FilePath $BravePath -ArgumentList "http://127.0.0.1:8000"
}
