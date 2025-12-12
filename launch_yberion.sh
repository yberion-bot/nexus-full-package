#!/bin/bash
# --- Yberion WSL Server Launch Helper ---

# Navigate to Nexus package folder
cd /mnt/d/nexus_full_package || { echo "Folder not found"; exit 1; }

# Ensure your user is in the docker group
if ! groups $USER | grep -qw docker; then
    echo "Adding user to docker group..."
    sudo groupadd -f docker
    sudo usermod -aG docker $USER
    echo "Please close WSL and reopen it, then re-run this script."
    exit 1
fi

# Ensure Docker service is running (WSL2 with Docker Desktop)
sudo service docker start 2>/dev/null || true

# Launch Docker Compose services
echo "Starting Yberion containers..."
docker-compose up -d

# Wait for containers to initialize
echo "Waiting 10 seconds for containers to start..."
sleep 10

# List running containers
docker ps

# Check if dashboard port is listening
if ss -tulnp | grep -q 5055; then
    echo "Dashboard port 5055 is listening."
else
    echo "Warning: Dashboard port 5055 not detected. Check containers."
fi

# Display URLs to access dashboard
WSL_IP=$(ip addr show eth0 | grep -oP '(?<=inet\s)\d+(\.\d+){3}')
echo ""
echo "Access the Yberion dashboard in your browser:"
echo "1) Localhost: http://localhost:5055/dashboard"
echo "2) WSL IP:   http://$WSL_IP:5055/dashboard"

# Tail logs (optional, uncomment if you want live output)
# docker-compose logs -f
