# Intelligent Medical System - Installation Script
# This script sets up both backend and frontend

Write-Host "🏥 Intelligent Medical System - Installation" -ForegroundColor Green
Write-Host "=============================================" -ForegroundColor Green
Write-Host ""

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$BackendPath = Join-Path $ScriptDir "backend"
$FrontendPath = Join-Path $ScriptDir "frontend-web"

# Check prerequisites
Write-Host "📋 Checking prerequisites..." -ForegroundColor Cyan

# Check Python
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✅ Python installed: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Python not found. Please install Python 3.11+ from https://python.org" -ForegroundColor Red
    exit 1
}

# Check Node.js
try {
    $nodeVersion = node --version 2>&1
    Write-Host "✅ Node.js installed: $nodeVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Node.js not found. Please install Node.js 18+ from https://nodejs.org" -ForegroundColor Red
    exit 1
}

# Check npm
try {
    $npmVersion = npm --version 2>&1
    Write-Host "✅ npm installed: v$npmVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ npm not found. Please install Node.js 18+ from https://nodejs.org" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "🔧 Installing Backend..." -ForegroundColor Cyan
Write-Host "========================" -ForegroundColor Cyan

# Backend setup
cd $BackendPath

Write-Host "Installing Python packages..." -ForegroundColor Yellow
pip install -r requirements.txt

if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ Backend packages installed" -ForegroundColor Green
} else {
    Write-Host "❌ Failed to install backend packages" -ForegroundColor Red
    exit 1
}

Write-Host "Running database migrations..." -ForegroundColor Yellow
python manage.py migrate

if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ Database migrations completed" -ForegroundColor Green
} else {
    Write-Host "❌ Failed to run migrations" -ForegroundColor Red
    exit 1
}

Write-Host "Seeding AI assistant data..." -ForegroundColor Yellow
python manage.py seed_ai_data

if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ AI data seeded successfully" -ForegroundColor Green
} else {
    Write-Host "⚠️  Warning: Failed to seed AI data (non-critical)" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "🌐 Installing Frontend..." -ForegroundColor Cyan
Write-Host "=========================" -ForegroundColor Cyan

cd $FrontendPath

Write-Host "Installing npm packages..." -ForegroundColor Yellow
npm install

if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ Frontend packages installed" -ForegroundColor Green
} else {
    Write-Host "❌ Failed to install frontend packages" -ForegroundColor Red
    exit 1
}

# Create .env file if it doesn't exist
if (-not (Test-Path ".env")) {
    Write-Host "Creating .env file..." -ForegroundColor Yellow
    @"
VITE_API_URL=http://localhost:8000/api/v1
VITE_WS_URL=ws://localhost:8000/ws
VITE_APP_NAME=Intelligent Medical System
"@ | Out-File -FilePath ".env" -Encoding UTF8
    Write-Host "✅ Environment file created" -ForegroundColor Green
} else {
    Write-Host "✅ Environment file already exists" -ForegroundColor Green
}

Write-Host ""
Write-Host "=============================================" -ForegroundColor Green
Write-Host "✨ Installation Complete! ✨" -ForegroundColor Green
Write-Host "=============================================" -ForegroundColor Green
Write-Host ""
Write-Host "📌 Next Steps:" -ForegroundColor Cyan
Write-Host ""
Write-Host "1. Create a superuser account:" -ForegroundColor White
Write-Host "   cd backend" -ForegroundColor Gray
Write-Host "   python manage.py createsuperuser" -ForegroundColor Gray
Write-Host ""
Write-Host "2. Start the system:" -ForegroundColor White
Write-Host "   powershell -ExecutionPolicy Bypass -File start-system.ps1" -ForegroundColor Gray
Write-Host ""
Write-Host "   Or manually:" -ForegroundColor White
Write-Host "   Terminal 1: cd backend && python manage.py runserver" -ForegroundColor Gray
Write-Host "   Terminal 2: cd frontend-web && npm run dev" -ForegroundColor Gray
Write-Host ""
Write-Host "3. Access the system:" -ForegroundColor White
Write-Host "   Web App:    http://localhost:3000" -ForegroundColor Gray
Write-Host "   Admin:      http://localhost:8000/admin" -ForegroundColor Gray
Write-Host "   API Docs:   http://localhost:8000/api/docs/" -ForegroundColor Gray
Write-Host ""
Write-Host "📚 Documentation:" -ForegroundColor Cyan
Write-Host "   - Quick Start: START_SYSTEM.md" -ForegroundColor Gray
Write-Host "   - Frontend Guide: FRONTEND_COMPLETE_GUIDE.md" -ForegroundColor Gray
Write-Host "   - Main README: README.md" -ForegroundColor Gray
Write-Host ""
Write-Host "🎉 Happy coding!" -ForegroundColor Green
Write-Host ""

cd $ScriptDir
