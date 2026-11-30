<#
.SYNOPSIS
    SkillBridge AI — Automated API Tester & Server Auto-Launcher
.DESCRIPTION
    Checks if the backend is running. If not, automatically starts it in the background,
    waits for readiness, and queries all endpoints.
#>

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$BaseUrl = "http://127.0.0.1:8099"

Write-Host "`n========================================================" -ForegroundColor Cyan
Write-Host "  SkillBridge AI: API Endpoints Check" -ForegroundColor White
Write-Host "========================================================`n" -ForegroundColor Cyan

# 1. Check if server is already running
$isServerRunning = $false
try {
    $null = Invoke-RestMethod -Uri "$BaseUrl/health" -TimeoutSec 2 -ErrorAction Stop
    $isServerRunning = $true
} catch {
    $isServerRunning = $false
}

# 2. If not running, start it automatically in the background
if (-not $isServerRunning) {
    Write-Host "[INFO] Backend server is not running. Starting it automatically in the background..." -ForegroundColor Yellow

    $pythonExe = if (Test-Path (Join-Path $ScriptDir ".venv\Scripts\python.exe")) {
        Join-Path $ScriptDir ".venv\Scripts\python.exe"
    } else {
        "python"
    }

    $backendDir = Join-Path $ScriptDir "backend"
    Start-Process powershell -WindowStyle Hidden -ArgumentList "-Command", "cd '$backendDir'; & '$pythonExe' -m uvicorn app.main:app --host 127.0.0.1 --port 8099"

    # Wait up to 10 seconds for server to be ready
    Write-Host "Waiting for server to become ready on $BaseUrl..." -ForegroundColor Cyan
    for ($i = 0; $i -lt 10; $i++) {
        Start-Sleep -Seconds 1
        try {
            $null = Invoke-RestMethod -Uri "$BaseUrl/health" -TimeoutSec 1 -ErrorAction Stop
            $isServerRunning = $true
            break
        } catch {
            Write-Host -NoNewline "."
        }
    }
    Write-Host ""
}

if (-not $isServerRunning) {
    Write-Host "[ERROR] Could not start backend server. Please run '.\run.ps1 backend' in a separate window." -ForegroundColor Red
    exit 1
}

Write-Host "[OK] Server is UP and listening on $BaseUrl!`n" -ForegroundColor Green

# 3. Test /health
Write-Host "1. Testing /health:" -ForegroundColor Cyan
$health = Invoke-RestMethod -Uri "$BaseUrl/health"
$health | ConvertTo-Json
Write-Host ""

# 4. Test /drive/status
Write-Host "2. Testing /drive/status:" -ForegroundColor Cyan
$driveStatus = Invoke-RestMethod -Uri "$BaseUrl/drive/status"
$driveStatus | ConvertTo-Json
Write-Host ""

# 5. Test /skills
Write-Host "3. Testing /skills:" -ForegroundColor Cyan
$skills = Invoke-RestMethod -Uri "$BaseUrl/skills"
$skills | ConvertTo-Json -Depth 3
Write-Host ""

# 6. Test Primary Workflow Execution
Write-Host "4. Testing /workflows/execute (Primary Study Notes Workflow):" -ForegroundColor Cyan
$bodyNotes = @{ prompt = "Find this week's class notes in my Drive and make study notes from them." } | ConvertTo-Json
$resNotes = Invoke-RestMethod -Uri "$BaseUrl/workflows/execute" -Method Post -Body $bodyNotes -ContentType "application/json"
Write-Host "Status: " -NoNewline; Write-Host $resNotes.status.ToUpper() -ForegroundColor Green
Write-Host "Skill Selected: " -NoNewline; Write-Host $resNotes.skill_selected -ForegroundColor Green
Write-Host "Source Document: " -NoNewline; Write-Host $resNotes.source_document.name -ForegroundColor Green
Write-Host "`nGenerated Study Notes Output Snippet:" -ForegroundColor Yellow
$lines = $resNotes.result_markdown -split "`n"
$lines[0..15] -join "`n"
Write-Host "...`n"

# 7. Test Second Accountant Workflow Execution
Write-Host "5. Testing /workflows/execute (Accounting Summary Workflow):" -ForegroundColor Cyan
$bodyLedger = @{ prompt = "Prepare this month's summary for DEMO Trading; the ledger is the file called DEMO-ledger-March in my Drive." } | ConvertTo-Json
$resLedger = Invoke-RestMethod -Uri "$BaseUrl/workflows/execute" -Method Post -Body $bodyLedger -ContentType "application/json"
Write-Host "Status: " -NoNewline; Write-Host $resLedger.status.ToUpper() -ForegroundColor Green
Write-Host "Skill Selected: " -NoNewline; Write-Host $resLedger.skill_selected -ForegroundColor Green
Write-Host "Source Document: " -NoNewline; Write-Host $resLedger.source_document.name -ForegroundColor Green
Write-Host "`nGenerated Financial Summary Output Snippet:" -ForegroundColor Yellow
$linesFin = $resLedger.result_markdown -split "`n"
$linesFin[0..15] -join "`n"
Write-Host "...`n"

Write-Host "========================================================" -ForegroundColor Green
Write-Host "  ALL API ENDPOINTS CHECKED SUCCESSFULLY!  " -ForegroundColor White
Write-Host "========================================================`n" -ForegroundColor Green
