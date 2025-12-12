# --- Yberion WSL Server PowerShell Launcher ---
# Save this as launch_yberion.ps1

# Ensure ExecutionPolicy allows scripts (run PowerShell as Admin once):
# Set-ExecutionPolicy RemoteSigned

# WSL distribution exact name
$WSLDistro = "Ubuntu-22.04"

# Path to your WSL launch script
$WSLScript = "/mnt/d/nexus_full_package/launch_yberion.sh"

# Launch WSL and run the script
Write-Host "Launching Yberion WSL server..." -ForegroundColor Cyan

# Run WSL command
wsl -d $WSLDistro -- bash -c "
# Ensure user is in docker group
if ! groups \$USER | grep -qw docker; then
    echo 'Adding user to docker group...'
    sudo groupadd -f docker
    sudo usermod -aG docker \$USER
    echo 'Please close WSL and reopen it, then re-run this script.'
    exit 1
fi

# Start Docker service
sudo service docker start 2>/dev/null || true

# Run the launch script
if [ -x $WSLScript ]; then
    $WSLScript
else
    echo 'Error: launch_yberion.sh is not executable or not found.'
fi
"
