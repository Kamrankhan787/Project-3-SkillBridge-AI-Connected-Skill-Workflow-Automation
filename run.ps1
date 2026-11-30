<#
.SYNOPSIS
    SkillBridge AI — Development Runner and Management Script (Windows 11 PowerShell)

.DESCRIPTION
    Automates virtual environment setup, dependency installation, testing,
    and launching the FastAPI backend and Next.js frontend.

.EXAMPLE
    .\run.ps1 setup        # Set up virtual environment and install dependencies
    .\run.ps1 test         # Run pytest test suite
    .\run.ps1 backend      # Start FastAPI backend (http://localhost:8099)
    .\run.ps1 frontend     # Start Next.js frontend (http://localhost:3000)
    .\run.ps1 all          # Launch both backend and frontend in separate windows
#>

param(
    [Parameter(Position=0)]
    [ValidateSet("setup", "test", "backend", "frontend", "all", "start", "stop", "status", "help")]
    [string]$Action = "help"
)

$ErrorActionPreference = "Stop"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path

function Write-Header {
    param([string]$Title)
    Write-Host "`n========================================================" -ForegroundColor Cyan
    Write-Host "  SkillBridge AI: $Title" -ForegroundColor White
    Write-Host "========================================================`n" -ForegroundColor Cyan
}

function Ensure-EnvFile {
    $envPath = Join-Path $ScriptDir ".env"
    $envExample = Join-Path $ScriptDir ".env.example"
    if (-not (Test-Path $envPath)) {
        if (Test-Path $envExample) {
            Copy-Item $envExample $envPath
            Write-Host "[OK] Created .env configuration from .env.example." -ForegroundColor Green
        } else {
            Write-Host "[WARN] .env.example not found." -ForegroundColor Yellow
        }
    }
}

function Setup-Environment {
    Write-Header "Environment Setup"
    Ensure-EnvFile

    # 1. Python Virtual Environment Setup
    $venvDir = Join-Path $ScriptDir ".venv"
    if (-not (Test-Path $venvDir)) {
        Write-Host "Creating Python virtual environment in .venv..." -ForegroundColor Cyan
        python -m venv $venvDir
    }
    $pythonExe = Join-Path $venvDir "Scripts\python.exe"

    Write-Host "Installing Python dependencies from requirements.txt..." -ForegroundColor Cyan
    & $pythonExe -m pip install --upgrade pip
    & $pythonExe -m pip install -r "$ScriptDir\requirements.txt"

    # 2. Frontend Setup
    $frontendDir = Join-Path $ScriptDir "frontend"
    Write-Host "Installing Frontend npm dependencies..." -ForegroundColor Cyan
    Push-Location $frontendDir
    try {
        npm install
    } finally {
        Pop-Location
    }

    Write-Host "`n[SUCCESS] Setup complete! You can now run '.\run.ps1 test' or '.\run.ps1 all'." -ForegroundColor Green
}

function Run-Tests {
    Write-Header "Running Automated Test Suite"
    Ensure-EnvFile
    $pythonExe = if (Test-Path (Join-Path $ScriptDir ".venv\Scripts\python.exe")) {
        Join-Path $ScriptDir ".venv\Scripts\python.exe"
    } else {
        "python"
    }

    Push-Location $ScriptDir
    try {
        & $pythonExe -m pytest backend/tests -v
    } finally {
        Pop-Location
    }
}

function Start-Backend {
    Write-Header "Starting FastAPI Backend Server"
    Ensure-EnvFile
    $pythonExe = if (Test-Path (Join-Path $ScriptDir ".venv\Scripts\python.exe")) {
        Join-Path $ScriptDir ".venv\Scripts\python.exe"
    } else {
        "python"
    }

    Write-Host "Listening on http://127.0.0.1:8099 (OpenAPI docs at http://127.0.0.1:8099/docs)" -ForegroundColor Green
    Push-Location (Join-Path $ScriptDir "backend")
    try {
        & $pythonExe -m uvicorn app.main:app --host 127.0.0.1 --port 8099 --reload
    } finally {
        Pop-Location
    }
}

function Start-Frontend {
    Write-Header "Starting Next.js Frontend Development Server"
    $frontendDir = Join-Path $ScriptDir "frontend"
    Push-Location $frontendDir
    try {
        Write-Host "Listening on http://localhost:3000" -ForegroundColor Green
        npm run dev
    } finally {
        Pop-Location
    }
}

function Start-All {
    Write-Header "Starting Full Stack (Backend + Frontend)"
    Ensure-EnvFile
    $pythonExe = if (Test-Path (Join-Path $ScriptDir ".venv\Scripts\python.exe")) {
        Join-Path $ScriptDir ".venv\Scripts\python.exe"
    } else {
        "python"
    }

    Write-Host "Launching Backend on http://localhost:8099 in separate window..." -ForegroundColor Cyan
    $backendDir = Join-Path $ScriptDir "backend"
    Start-Process powershell -ArgumentList "-NoExit", "-ExecutionPolicy", "Bypass", "-Command", "Set-Location -LiteralPath '$backendDir'; & '$pythonExe' -m uvicorn app.main:app --host 127.0.0.1 --port 8099 --reload"

    Start-Sleep -Seconds 2

    Write-Host "Launching Frontend on http://localhost:3000 in separate window..." -ForegroundColor Cyan
    $frontendDir = Join-Path $ScriptDir "frontend"
    Start-Process powershell -ArgumentList "-NoExit", "-ExecutionPolicy", "Bypass", "-Command", "Set-Location -LiteralPath '$frontendDir'; npm run dev"

    Write-Host "`n[OK] Both services launched successfully in separate windows!" -ForegroundColor Green
    Write-Host "Backend API:  http://localhost:8099 (Docs: http://localhost:8099/docs)" -ForegroundColor Yellow
    Write-Host "Frontend App: http://localhost:3000" -ForegroundColor Yellow
}

function Start-BackgroundBackend {
    Write-Header "Starting FastAPI Backend in Background"
    Ensure-EnvFile
    $pythonExe = if (Test-Path (Join-Path $ScriptDir ".venv\Scripts\python.exe")) {
        Join-Path $ScriptDir ".venv\Scripts\python.exe"
    } else {
        "python"
    }

    # Check if already running
    try {
        $null = Invoke-RestMethod -Uri "http://127.0.0.1:8099/health" -TimeoutSec 1 -ErrorAction Stop
        Write-Host "[OK] Backend server is ALREADY running on http://127.0.0.1:8099" -ForegroundColor Green
        return
    } catch {
        # Not running, proceed
    }

    $backendDir = Join-Path $ScriptDir "backend"
    Start-Process -FilePath $pythonExe -ArgumentList "-m uvicorn app.main:app --host 127.0.0.1 --port 8099" -WorkingDirectory $backendDir -WindowStyle Hidden

    Write-Host "Waiting for backend to initialize on http://127.0.0.1:8099..." -ForegroundColor Cyan
    $ready = $false
    for ($i = 0; $i -lt 10; $i++) {
        Start-Sleep -Seconds 1
        try {
            $null = Invoke-RestMethod -Uri "http://127.0.0.1:8099/health" -TimeoutSec 1 -ErrorAction Stop
            $ready = $true
            break
        } catch {
            Write-Host -NoNewline "."
        }
    }
    Write-Host ""

    if ($ready) {
        Write-Host "[SUCCESS] Backend is running in the background on http://127.0.0.1:8099!" -ForegroundColor Green
        Write-Host "You can now run any Invoke-RestMethod command in this terminal." -ForegroundColor Yellow
    } else {
        Write-Host "[WARN] Backend process started, but healthcheck timed out. Check python / uvicorn." -ForegroundColor Yellow
    }
}

function Stop-Backend {
    Write-Header "Stopping SkillBridge AI Processes"
    $found = $false
    # Find processes listening on port 8099
    try {
        $netstat = netstat -ano | Select-String ":8099"
        foreach ($line in $netstat) {
            $parts = ($line.ToString().Trim() -split "\s+")
            if ($parts.Length -ge 5) {
                $pidToKill = $parts[-1]
                if ($pidToKill -match "^\d+$" -and $pidToKill -ne "0") {
                    Stop-Process -Id [int]$pidToKill -Force -ErrorAction SilentlyContinue
                    Write-Host "[OK] Stopped process listening on port 8099 (PID: $pidToKill)" -ForegroundColor Green
                    $found = $true
                }
            }
        }
    } catch {
        # ignore netstat error
    }

    if (-not $found) {
        Write-Host "[INFO] No running backend process found on port 8099." -ForegroundColor Yellow
    } else {
        Write-Host "[SUCCESS] Backend stopped." -ForegroundColor Green
    }
}

function Get-ServerStatus {
    Write-Header "Checking SkillBridge AI Server Status"
    try {
        $health = Invoke-RestMethod -Uri "http://127.0.0.1:8099/health" -TimeoutSec 2 -ErrorAction Stop
        Write-Host "[ONLINE] Backend server is ACTIVE on http://127.0.0.1:8099" -ForegroundColor Green
        $health | ConvertTo-Json
    } catch {
        Write-Host "[OFFLINE] Backend server is NOT running on http://127.0.0.1:8099" -ForegroundColor Red
        Write-Host "Run '.\run.ps1 start' to start it in the background." -ForegroundColor Yellow
    }
}

function Show-Help {
    Write-Host @"
SkillBridge AI — Development Runner Commands:

  .\run.ps1 start      Start the FastAPI backend in the background (silent, non-blocking).
  .\run.ps1 stop       Stop any background backend processes on port 8099.
  .\run.ps1 status     Check if http://127.0.0.1:8099 is active and healthy.
  .\run.ps1 backend    Start the FastAPI backend in the current terminal (interactive).
  .\run.ps1 frontend   Start the Next.js UI on port 3000.
  .\run.ps1 all        Launch both backend and frontend in separate terminals.
  .\run.ps1 test       Execute the automated pytest suite (27 tests).
  .\run.ps1 setup      Create virtualenv and install all Python + Node dependencies.
  .\run.ps1 help       Show this command reference.
"@
}

switch ($Action) {
    "setup"    { Setup-Environment }
    "test"     { Run-Tests }
    "backend"  { Start-Backend }
    "frontend" { Start-Frontend }
    "all"      { Start-All }
    "start"    { Start-BackgroundBackend }
    "stop"     { Stop-Backend }
    "status"   { Get-ServerStatus }
    Default    { Show-Help }
}
