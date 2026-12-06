# AI-WAF Automated Prerequisites & Tools Installer for Windows 11
# DEPI Graduation Project Team

$ErrorActionPreference = "Continue"

Write-Host "======================================================" -ForegroundColor Cyan
Write-Host "🚀 AI-WAF: Automated Tools & Environment Setup (Win 11)" -ForegroundColor Green
Write-Host "======================================================" -ForegroundColor Cyan

# 1. Execution Policy
Write-Host "`n[1/6] Configuring PowerShell Execution Policy..." -ForegroundColor Yellow
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned -Force
Write-Host "✔ Execution policy set to RemoteSigned." -ForegroundColor Green

# 2. Check Python
Write-Host "`n[2/6] Checking Python 3.12..." -ForegroundColor Yellow
$py = Get-Command python -ErrorAction SilentlyContinue
if (-not $py) {
    Write-Host "Installing Python 3.12 via winget..." -ForegroundColor Cyan
    winget install -e --id Python.Python.3.12 --scope user --override "/passive PrependPath=1" --accept-package-agreements --accept-source-agreements
    $env:Path = [System.Environment]::GetEnvironmentVariable("Path","User") + ";" + [System.Environment]::GetEnvironmentVariable("Path","Machine")
} else {
    Write-Host "✔ Python found: $(python --version)" -ForegroundColor Green
}

# 3. Check Node.js
Write-Host "`n[3/6] Checking Node.js (v22+ LTS)..." -ForegroundColor Yellow
$node = Get-Command node -ErrorAction SilentlyContinue
if (-not $node) {
    Write-Host "Installing Node.js LTS via winget..." -ForegroundColor Cyan
    winget install -e --id OpenJS.NodeJS.LTS --scope user --silent --accept-package-agreements --accept-source-agreements
    $env:Path = [System.Environment]::GetEnvironmentVariable("Path","User") + ";" + [System.Environment]::GetEnvironmentVariable("Path","Machine")
} else {
    Write-Host "✔ Node.js found: $(node --version)" -ForegroundColor Green
}

# 4. Create / Verify Virtual Environment
Write-Host "`n[4/6] Setting up Python Virtual Environment (.venv)..." -ForegroundColor Yellow
$ProjectRoot = Split-Path -Parent $PSScriptRoot
Set-Location $ProjectRoot

if (-not (Test-Path "$ProjectRoot\.venv")) {
    Write-Host "Creating fresh virtual environment..." -ForegroundColor Cyan
    python -m venv .venv
}
Write-Host "Upgrading pip and installing dependencies..." -ForegroundColor Cyan
& "$ProjectRoot\.venv\Scripts\python.exe" -m pip install --upgrade pip
& "$ProjectRoot\.venv\Scripts\python.exe" -m pip install -r requirements.txt -r requirements-dashboard.txt -r requirements-training.txt
& "$ProjectRoot\.venv\Scripts\python.exe" -m pip install pytest pytest-asyncio sqlmap requests reportlab

# 5. Local Port Firewall Rules (Non-fatal if not elevated)
Write-Host "`n[5/6] Registering Local Firewall Rules..." -ForegroundColor Yellow
try {
    New-NetFirewallRule -DisplayName "AI-WAF Gateway (8080)" -Direction Inbound -LocalPort 8080 -Protocol TCP -Action Allow -ErrorAction SilentlyContinue | Out-Null
    New-NetFirewallRule -DisplayName "OWASP Juice Shop (3000)" -Direction Inbound -LocalPort 3000 -Protocol TCP -Action Allow -ErrorAction SilentlyContinue | Out-Null
    New-NetFirewallRule -DisplayName "Streamlit SOC (8501)" -Direction Inbound -LocalPort 8501 -Protocol TCP -Action Allow -ErrorAction SilentlyContinue | Out-Null
    Write-Host "✔ Firewall rules registered." -ForegroundColor Green
} catch {
    Write-Host "ℹ Run as Administrator to register firewall rules, or allow when prompted." -ForegroundColor DarkYellow
}

# 6. Sanity Health Check
Write-Host "`n[6/6] Executing Final System Sanity Verification..." -ForegroundColor Yellow
& "$ProjectRoot\.venv\Scripts\python.exe" -c "
import fastapi, uvicorn, sklearn, streamlit, plotly, pytest, reportlab
print('✔ All core libraries verified and functional!')
"

Write-Host "`n======================================================" -ForegroundColor Green
Write-Host "🎉 SETUP COMPLETE! You are ready to run the tests!" -ForegroundColor Green
Write-Host "Next: Refer to AI_WAF_Verification_and_Testing_Manual.pdf" -ForegroundColor Cyan
Write-Host "======================================================" -ForegroundColor Green
