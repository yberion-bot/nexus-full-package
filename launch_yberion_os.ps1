# Yberion OS PowerShell Launcher
# Usage: Right-click → Run with PowerShell, or ./launch_yberion_os.ps1
# Optional: Add -Headless for service mode

param(
    [switch]$Headless = $false,
    [ValidateSet('INFO', 'DEBUG', 'WARNING', 'ERROR')]
    [string]$LogLevel = 'INFO'
)

# Navigate to workspace
Set-Location D:\nexus_full_package

# Activate venv
& .\.venv\Scripts\Activate.ps1

# Build arguments
$args_list = @()
if ($Headless) {
    $args_list += '--headless'
}
if ($LogLevel -ne 'INFO') {
    $args_list += '--log-level', $LogLevel
}

# Launch Yberion OS
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "🌟 Launching Yberion OS Phase 0" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Mode: $(if ($Headless) { 'Headless (Service)' } else { 'GUI (Desktop)' })" -ForegroundColor Yellow
Write-Host "LogLevel: $LogLevel" -ForegroundColor Yellow
Write-Host ""

# Execute
python yberion_os_main.py @args_list
