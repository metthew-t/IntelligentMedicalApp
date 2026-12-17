# Intelligent Medical System - Startup Script
# This script starts both backend and frontend automatically

Write-Host "🏥 Starting Intelligent Medical System..." -ForegroundColor Green
Write-Host ""

# Get the script directory
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path

# Backend path
$BackendPath = Join-Path $ScriptDir "backend"

# Frontend path  
$FrontendPath = Join-Path $ScriptDir "frontend-web"

# Check if paths exist
if (-not (Test-Path $BackendPath)) {
    Write-Host "❌ Backend directory not found at: $BackendPath" -ForegroundColor Red
    Write-Host "Please ensure you're running this from the project root directory" -ForegroundColor Yellow
    exit 1
}

if (-not (Test-Path $FrontendPath)) {
    Write-Host "❌ Frontend directory not found at: $FrontendPath" -ForegroundColor Red
    Write-Host "Please run setup first. See START_SYSTEM.md" -ForegroundColor Yellow
    exit 1
}

# Start Backend Server
Write-Host "🚀 Starting Backend Server..." -ForegroundColor Cyan
$BackendProcess = Start-Process powershell -ArgumentList @(
    "-NoExit",
    "-Command",
    "cd '$BackendPath'; Write-Host '🔧 Backend Server Starting...' -ForegroundColor Green; py manage.py runserver"
) -PassThru

Write-Host "✅ Backend server starting on http://localhost:8000" -ForegroundColor Green
Write-Host ""

# Wait for backend to start
Write-Host "⏳ Waiting for backend to initialize (5 seconds)..." -ForegroundColor Yellow
Start-Sleep -Seconds 5

# Start Frontend Server
Write-Host "🚀 Starting Frontend Web App..." -ForegroundColor Cyan
$FrontendProcess = Start-Process powershell -ArgumentList @(
    "-NoExit", 
    "-Command",
    "cd '$FrontendPath'; Write-Host '🌐 Web App Starting...' -ForegroundColor Green; npm run dev"
) -PassThru

Write-Host "✅ Web app starting on http://localhost:3000" -ForegroundColor Green
Write-Host ""

# Wait for frontend to start
Write-Host "⏳ Waiting for frontend to initialize (10 seconds)..." -ForegroundColor Yellow
Start-Sleep -Seconds 10

# Open browser
Write-Host "🌐 Opening web browser..." -ForegroundColor Cyan
Start-Process "http://localhost:3000"

Write-Host ""
Write-Host "✨ System Started Successfully! ✨" -ForegroundColor Green
Write-Host ""
Write-Host "📌 URLs:" -ForegroundColor Cyan
Write-Host "   Web App:    http://localhost:3000" -ForegroundColor White
Write-Host "   Backend:    http://localhost:8000" -ForegroundColor White
Write-Host "   Admin:      http://localhost:8000/admin" -ForegroundColor White
Write-Host "   API Docs:   http://localhost:8000/api/docs/" -ForegroundColor White
Write-Host ""
Write-Host "🛑 To stop: Close both PowerShell windows or press Ctrl+C in each" -ForegroundColor Yellow
Write-Host ""
Write-Host "Press any key to exit this window (servers will keep running)..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
