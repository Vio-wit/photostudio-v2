param(
  [switch]$SkipFrontend
)

$ErrorActionPreference = "Stop"
$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$backendPath = Join-Path $projectRoot "backend"
$frontendPath = Join-Path $projectRoot "frontend"
$venvPath = Join-Path $backendPath ".venv"
$pythonExe = Join-Path $venvPath "Scripts\python.exe"

if (-not (Test-Path -LiteralPath $venvPath)) {
  Write-Host "[setup] Creating backend virtual environment..."
  python -m venv $venvPath
}

Write-Host "[setup] Installing backend dependencies..."
& $pythonExe -m pip install --upgrade pip
& $pythonExe -m pip install -r (Join-Path $backendPath "requirements.txt")

if (-not $SkipFrontend) {
  Write-Host "[setup] Installing frontend dependencies..."
  Push-Location $frontendPath
  npm install
  Pop-Location
}

Write-Host "[setup] Done."
