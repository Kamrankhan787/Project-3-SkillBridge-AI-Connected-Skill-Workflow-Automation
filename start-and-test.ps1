<#
.SYNOPSIS
    SkillBridge AI - One-Click Start and Test Script
    Kills any conflicting servers, starts Project 3, runs all manual tests, shows results.
#>

$ErrorActionPreference = "SilentlyContinue"
$P3 = Split-Path -Parent $MyInvocation.MyCommand.Path
$PORT = 8099
$PYTHON = "$P3\.venv\Scripts\python.exe"

Write-Host "`n========================================================" -ForegroundColor Cyan
Write-Host "  SkillBridge AI - Start and Test" -ForegroundColor White
Write-Host "========================================================`n" -ForegroundColor Cyan

# Step 1: Kill any server on the target port
Write-Host "[1/5] Clearing port $PORT..." -ForegroundColor Yellow
@(8000, 8080, 8099) | ForEach-Object {
    $p = $_
    $lines = netstat -ano 2>$null | Select-String ":$p\s.*LISTENING"
    foreach ($line in $lines) {
        $pid_ = ($line.ToString().Trim() -split '\s+')[-1]
        if ($pid_ -match '^\d+$') {
            taskkill /PID $pid_ /F 2>$null | Out-Null
            Write-Host "  Freed port $p (PID $pid_)" -ForegroundColor Gray
        }
    }
}
Start-Sleep 2
Write-Host "  Done.`n" -ForegroundColor Green

# Step 2: Run tests first
Write-Host "[2/5] Running automated test suite..." -ForegroundColor Yellow
$testResult = & $PYTHON -m pytest "$P3\backend\tests" -q 2>&1
$lastLine = ($testResult | Select-Object -Last 3) -join " "
if ($lastLine -match "27 passed") {
    Write-Host "  TESTS: 27/27 PASSED`n" -ForegroundColor Green
} else {
    Write-Host "  TESTS: $lastLine`n" -ForegroundColor Red
}

# Step 3: Start the backend
Write-Host "[3/5] Starting Project 3 backend on port $PORT..." -ForegroundColor Yellow
$proc = Start-Process -FilePath $PYTHON `
    -ArgumentList "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "$PORT" `
    -WorkingDirectory "$P3\backend" `
    -PassThru -WindowStyle Hidden

# Wait for server to be ready
$ready = $false
for ($i = 0; $i -lt 12; $i++) {
    Start-Sleep 1
    try {
        $null = Invoke-RestMethod "http://127.0.0.1:$PORT/health" -TimeoutSec 1 -ErrorAction Stop
        $ready = $true
        break
    } catch { Write-Host -NoNewline "." }
}
Write-Host ""
if (-not $ready) {
    Write-Host "  ERROR: Server did not start. Check Python/uvicorn." -ForegroundColor Red
    exit 1
}
Write-Host "  Server is UP on http://127.0.0.1:$PORT`n" -ForegroundColor Green

# Step 4: Run all API checks
Write-Host "[4/5] Running API tests...`n" -ForegroundColor Yellow

function Test-Endpoint($label, $method, $url, $body=$null) {
    try {
        if ($body) {
            $r = Invoke-RestMethod -Uri $url -Method $method -Body $body -ContentType "application/json" -ErrorAction Stop
        } else {
            $r = Invoke-RestMethod -Uri $url -Method $method -ErrorAction Stop
        }
        return $r
    } catch {
        Write-Host "  FAIL [$label]: $($_.Exception.Message)" -ForegroundColor Red
        return $null
    }
}

# Health
$h = Test-Endpoint "Health" GET "http://127.0.0.1:$PORT/health"
Write-Host "  /health" -ForegroundColor Cyan
Write-Host "    status:  $($h.status)  |  app: $($h.app)  |  version: $($h.version)" -ForegroundColor White

# Drive Status
$d = Test-Endpoint "DriveStatus" GET "http://127.0.0.1:$PORT/drive/status"
Write-Host "`n  /drive/status" -ForegroundColor Cyan
Write-Host "    is_mock_mode: $($d.is_mock_mode)  |  is_authenticated: $($d.is_authenticated)" -ForegroundColor White

# Skills
$skills = Test-Endpoint "Skills" GET "http://127.0.0.1:$PORT/skills"
Write-Host "`n  /skills" -ForegroundColor Cyan
foreach ($s in $skills) {
    Write-Host "    - $($s.name): $($s.description.Substring(0, [Math]::Min(60, $s.description.Length)))..." -ForegroundColor White
}

# Demo 1 - Study Notes
$b1 = '{"prompt":"Find this week''s class notes in my Drive and make study notes from them."}'
$r1 = Test-Endpoint "StudyNotes" POST "http://127.0.0.1:$PORT/workflows/execute" $b1
Write-Host "`n  /workflows/execute  [DEMO 1 - Study Notes]" -ForegroundColor Cyan
Write-Host "    status:        $($r1.status)" -ForegroundColor $(if ($r1.status -eq 'success') {'Green'} else {'Red'})
Write-Host "    skill:         $($r1.skill_selected)" -ForegroundColor White
Write-Host "    source:        $($r1.source_document.name)" -ForegroundColor White
Write-Host "    is_mock:       $($r1.is_mock_drive)" -ForegroundColor White
Write-Host "    valid:         $($r1.validation.is_valid)" -ForegroundColor White

# Demo 2 - Financial Summary
$b2 = '{"prompt":"Prepare this month''s summary for DEMO Trading; the ledger is the file called DEMO-ledger-March in my Drive."}'
$r2 = Test-Endpoint "Financial" POST "http://127.0.0.1:$PORT/workflows/execute" $b2
Write-Host "`n  /workflows/execute  [DEMO 2 - Financial Summary]" -ForegroundColor Cyan
Write-Host "    status:        $($r2.status)" -ForegroundColor $(if ($r2.status -eq 'success') {'Green'} else {'Red'})
Write-Host "    skill:         $($r2.skill_selected)" -ForegroundColor White
Write-Host "    source:        $($r2.source_document.name)" -ForegroundColor White
Write-Host "    valid:         $($r2.validation.is_valid)" -ForegroundColor White

# Demo 3 - Ambiguity
$b3 = '{"prompt":"Find Chemistry class notes in my Drive and make study notes from them."}'
$r3 = Test-Endpoint "Ambiguity" POST "http://127.0.0.1:$PORT/workflows/execute" $b3
Write-Host "`n  /workflows/execute  [DEMO 3 - Ambiguity Detection]" -ForegroundColor Cyan
Write-Host "    status:        $($r3.status)" -ForegroundColor $(if ($r3.status -eq 'needs_clarification') {'Green'} else {'Red'})
Write-Host "    candidates:    $($r3.candidate_documents.Count) files found" -ForegroundColor White
Write-Host "    message:       $($r3.clarification_message)" -ForegroundColor White

# Demo 4 - Missing file
$b4 = '{"prompt":"Make study notes from NonExistentFile9999.docx in my Drive."}'
$r4 = Test-Endpoint "MissingFile" POST "http://127.0.0.1:$PORT/workflows/execute" $b4
Write-Host "`n  /workflows/execute  [DEMO 4 - Missing File]" -ForegroundColor Cyan
Write-Host "    status:        $($r4.status)" -ForegroundColor $(if ($r4.status -eq 'failed') {'Green'} else {'Red'})
Write-Host "    message:       $($r4.clarification_message)" -ForegroundColor White

# Step 5: Summary
Write-Host "`n[5/5] Summary" -ForegroundColor Yellow
Write-Host "========================================================" -ForegroundColor Cyan
$allPassed = ($r1.status -eq 'success') -and ($r2.status -eq 'success') -and ($r3.status -eq 'needs_clarification') -and ($r4.status -eq 'failed')
if ($allPassed) {
    Write-Host "  ALL CHECKS PASSED - SkillBridge AI is working correctly!" -ForegroundColor Green
} else {
    Write-Host "  Some checks did not pass. See results above." -ForegroundColor Yellow
}

Write-Host "`n  API Docs:   http://127.0.0.1:$PORT/docs" -ForegroundColor Cyan
Write-Host "  Frontend:   cd frontend && npm run dev  (then open http://localhost:3000)" -ForegroundColor Cyan
Write-Host "`n  Server is still running on port $PORT. Press Ctrl+C to stop it." -ForegroundColor Yellow
Write-Host "========================================================`n" -ForegroundColor Cyan

# Keep server alive
try { Wait-Process -Id $proc.Id } catch { }
