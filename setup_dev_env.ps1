# Yberion OS Phase 0 - Development Environment Setup
# PowerShell script for Windows
# Run: powershell -ExecutionPolicy Bypass -File setup_dev_env.ps1

param (
    [switch]$SkipInstall
)

Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host " Yberion OS Phase 0 - Development Environment Setup" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

$WorkspaceRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$VenvPath      = Join-Path $WorkspaceRoot ".venv"
$PythonExe     = ""

Write-Host "Workspace: $WorkspaceRoot" -ForegroundColor Green
Write-Host ""

# FIND PYTHON
Write-Host "Searching for Python..." -ForegroundColor Yellow

$PythonList = @()
$commands = @("python", "python3", "py")

foreach ($cmd in $commands) {
    try {
        $result = & $cmd --version 2>$null
        if ($result) {
            $full = (Get-Command $cmd).Source
            $PythonList += $full
            Write-Host "  Found: $cmd -> $result" -ForegroundColor Green
        }
    } catch { }
}

if ($PythonList.Count -eq 0) {
    Write-Host "ERROR: Python not found on PATH" -ForegroundColor Red
    Write-Host "Install from https://www.python.org" -ForegroundColor Yellow
    Write-Host "Or run: python auto_python_bootstrap.py" -ForegroundColor Yellow
    exit 1
}

$PythonExe = $PythonList[0]
Write-Host "Using: $PythonExe" -ForegroundColor Green
Write-Host ""

# CREATE VENV
if (Test-Path $VenvPath) {
    Write-Host "Virtual environment exists - skipping creation" -ForegroundColor Gray
} else {
    Write-Host "Creating virtual environment..." -ForegroundColor Yellow
    & $PythonExe -m venv $VenvPath
    
    if ($LASTEXITCODE -ne 0) {
        Write-Host "ERROR: Failed to create venv" -ForegroundColor Red
        exit 1
    }
}

Write-Host "Venv: $VenvPath" -ForegroundColor Green
Write-Host ""

# ACTIVATE VENV
if ($env:OS -eq "Windows_NT") {
    $ActivateScript = Join-Path $VenvPath "Scripts\Activate.ps1"
    Write-Host "Activating: $ActivateScript" -ForegroundColor Yellow
    . $ActivateScript
} else {
    $ActivateScript = Join-Path $VenvPath "bin/activate"
    . $ActivateScript
}

if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Could not activate venv" -ForegroundColor Red
    exit 1
}

Write-Host "Venv activated" -ForegroundColor Green
Write-Host ""

# INSTALL DEPENDENCIES
if (-not $SkipInstall) {
    $ReqFile = Join-Path $WorkspaceRoot "requirements_phase0.txt"
    
    if (Test-Path $ReqFile) {
        Write-Host "Installing dependencies from $ReqFile..." -ForegroundColor Yellow
        pip install --upgrade pip
        pip install -r $ReqFile
        Write-Host "Dependencies installed" -ForegroundColor Green
    } else {
        Write-Host "WARNING: requirements_phase0.txt not found" -ForegroundColor DarkYellow
    }
} else {
    Write-Host "Skipping install (SkipInstall flag)" -ForegroundColor Yellow
}

Write-Host ""

# CONFIGURE VS CODE
$VSCodeDir = Join-Path $WorkspaceRoot ".vscode"

if (-not (Test-Path $VSCodeDir)) {
    New-Item -ItemType Directory -Path $VSCodeDir -Force | Out-Null
}

$SettingsPath = Join-Path $VSCodeDir "settings.json"

if ($env:OS -eq "Windows_NT") {
    $PythonPathForVSCode = (Join-Path $VenvPath "Scripts\python.exe")
} else {
    $PythonPathForVSCode = (Join-Path $VenvPath "bin/python3")
}

# Convert backslashes to forward slashes for JSON
$PythonPathForVSCode = $PythonPathForVSCode.Replace("\", "/")

$SettingsJson = @"
{
    "python.defaultInterpreterPath": "$PythonPathForVSCode",
    "python.terminal.activateEnvironment": true,
    "python.analysis.autoImportCompletions": true,
    "python.languageServer": "Pylance"
}
"@

$SettingsJson | Set-Content -Path $SettingsPath -Encoding UTF8
Write-Host "VS Code configured: $SettingsPath" -ForegroundColor Green
Write-Host ""

# DONE
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host " Environment READY" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "  1) Reload VS Code: Ctrl+Shift+P -> Reload Window" -ForegroundColor Gray
Write-Host "  2) Run tests: python test_phase0.py" -ForegroundColor Gray
Write-Host "  3) Launch: python yberion_os_main.py" -ForegroundColor Gray
Write-Host ""
