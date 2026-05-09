$ErrorActionPreference = "Stop"
$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$logDir = Join-Path $projectRoot "backend\logs"
$backendLog = Join-Path $logDir "backend-console.log"
$frontendLog = Join-Path $logDir "frontend-console.log"

Write-Host "==== Recent Backend Logs ===="
if (Test-Path -LiteralPath $backendLog) {
  Get-Content -LiteralPath $backendLog -Tail 80
} else {
  Write-Host "No backend log found at $backendLog"
}

Write-Host ""
Write-Host "==== Recent Frontend Logs ===="
if (Test-Path -LiteralPath $frontendLog) {
  Get-Content -LiteralPath $frontendLog -Tail 80
} else {
  Write-Host "No frontend log found at $frontendLog"
}

