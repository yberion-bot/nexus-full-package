#!/bin/bash
# =========================================================
# Yberion Full Self-Contained Export Script
# Prepares a ZIP with UCK, dependencies, configs, and a launch environment
# Fully runnable on any Linux/WSL system without external setup
# =========================================================

# -------------------- CONFIG --------------------
UCK_DIR="$HOME/yberion/uck_core"
DEPENDENCIES_DIR="$HOME/yberion/dependencies"
CONFIG_DIR="$HOME/yberion/config"
LOGS_DIR="$HOME/yberion/logs"
BACKUP_DIR="$HOME/yberion_backup"
ZIP_NAME="yberion_full_selfcontained.zip"
LAUNCH_SCRIPT="launch_yberion.sh"

# -------------------- PREPARE BACKUP --------------------
echo "[*] Preparing backup folder..."
mkdir -p "$BACKUP_DIR"
cd "$BACKUP_DIR" || exit 1
rm -rf ./*

# -------------------- COPY COMPONENTS --------------------
echo "[*] Copying UCK core..."
cp -r "$UCK_DIR" ./uck_core

echo "[*] Copying dependencies..."
cp -r "$DEPENDENCIES_DIR" ./dependencies

echo "[*] Copying configs and launch scripts..."
cp -r "$CONFIG_DIR" ./config

echo "[*] Copying logs (optional)..."
cp -r "$LOGS_DIR" ./logs

# -------------------- NORMALIZE SCRIPTS --------------------
echo "[*] Normalizing shell scripts..."
find . -type f -name "*.sh" -exec dos2unix {} \; 2>/dev/null
chmod +x ./config/*.sh

# -------------------- CREATE SELF-CONTAINED LAUNCH --------------------
echo "[*] Creating self-contained launch wrapper..."
cat > "$LAUNCH_SCRIPT" << 'EOF'
#!/bin/bash

# Self-contained launch for Yberion environment
CURRENT_DIR=$(pwd)
export YBERION_HOME="$CURRENT_DIR"

echo "[*] Activating Yberion environment..."
# Add dependencies to PATH if needed
export PATH="$YBERION_HOME/dependencies:$PATH"

echo "[*] Starting UCK kernel..."
bash "$YBERION_HOME/config/launch_yberion.sh"
EOF
chmod +x "$LAUNCH_SCRIPT"

# -------------------- CREATE ZIP --------------------
echo "[*] Creating ZIP archive..."
zip -r "$ZIP_NAME" ./* > /dev/null

# -------------------- FINISH --------------------
echo "[+] Self-contained backup complete!"
echo "[+] ZIP created at: $BACKUP_DIR/$ZIP_NAME"
echo "[+] To restore: unzip $ZIP_NAME -d ~/yberion_restore && cd ~/yberion_restore && bash launch_yberion.sh"
