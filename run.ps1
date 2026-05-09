$ErrorActionPreference = "Stop"
$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$backendPath = Join-Path $projectRoot "backend"
$frontendPath = Join-Path $projectRoot "frontend"
$pythonExe = Join-Path $backendPath ".venv\Scripts\python.exe"
$logDir = Join-Path $backendPath "logs"

if (-not (Test-Path -LiteralPath $pythonExe)) {
  throw "Virtual environment not found. Please run .\setup.ps1 first."
}

if (-not (Test-Path -LiteralPath $logDir)) {
  New-Item -ItemType Directory -Path $logDir | Out-Null
}

$backendLog = Join-Path $logDir "backend-console.log"
$frontendLog = Join-Path $logDir "frontend-console.log"

# Clean up stale project processes so repeated runs don't stack multiple servers.
Get-CimInstance Win32_Process |
  Where-Object {
    ($_.Name -match "python|node") -and
    $_.CommandLine -and
    $_.CommandLine.Contains($projectRoot)
  } |
  ForEach-Object {
    try {
      Stop-Process -Id $_.ProcessId -Force -ErrorAction Stop
    } catch {
      Write-Warning "Failed to stop stale process $($_.ProcessId): $($_.Exception.Message)"
    }
  }

Write-Host "========================================"
Write-Host "PhotoStudio v2"
Write-Host "Backend:  http://127.0.0.1:8888"
Write-Host "Frontend: http://127.0.0.1:5173"
Write-Host "Log files:"
Write-Host "- $backendLog"
Write-Host "- $frontendLog"
Write-Host "Default users:"
Write-Host "- admin / admin123"
Write-Host "- owner / owner123"
Write-Host "- photographer / photo123"
Write-Host "- customer / customer123"
Write-Host "========================================"

$backendCmd = @"
`$ErrorActionPreference = 'Continue'
`$PSNativeCommandUseErrorActionPreference = `$false
Set-Location -LiteralPath '$backendPath'
& '$pythonExe' -m uvicorn app.main:app --host 127.0.0.1 --port 8888 --reload --log-level debug --access-log *>> '$backendLog'
"@

$frontendCmd = @"
`$ErrorActionPreference = 'Continue'
`$PSNativeCommandUseErrorActionPreference = `$false
Set-Location -LiteralPath '$frontendPath'
npm run dev -- --host 127.0.0.1 --port 5173 --strictPort *>> '$frontendLog'
"@

Start-Process powershell -ArgumentList "-NoExit", "-Command", $backendCmd
Start-Process powershell -ArgumentList "-NoExit", "-Command", $frontendCmd

Write-Host "Started backend/frontend in visible PowerShell windows."
Write-Host "If blank page happens, check frontend log first: $frontendLog"
Write-Host "If API fails, check backend log first: $backendLog"
