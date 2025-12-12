"""
Yberion OS Phase 0 - Auto Python Bootstrap
==========================================
Automatically detects/installs Python, creates venv, and configures VS Code.

Usage:
    python auto_python_bootstrap.py
    
Or if Python isn't installed:
    - Windows: download python from https://www.python.org and run this
    - Linux/macOS: python3 auto_python_bootstrap.py
"""

import os
import sys
import subprocess
import platform
import shutil
from pathlib import Path

VENV_DIR = Path(".venv")
WORKSPACE_ROOT = Path(__file__).parent

def run(cmd, shell=True, check=True):
    """Run a shell command."""
    return subprocess.run(cmd, shell=shell, check=check)

def python_exists():
    """Check if Python is available."""
    try:
        run("python --version", check=True)
        return True
    except:
        return False

def install_python_windows():
    """Install Python on Windows."""
    print("Downloading Python installer (this may take a moment)...")
    try:
        import urllib.request
        url = "https://www.python.org/ftp/python/3.12.1/python-3.12.1-amd64.exe"
        installer = "python_installer.exe"
        urllib.request.urlretrieve(url, installer)
        
        print("Running silent Python install...")
        run(f'"{installer}" /quiet InstallAllUsers=1 PrependPath=1 Include_launcher=1')
        print("✓ Python installed")
        
        # Clean up
        if os.path.exists(installer):
            os.remove(installer)
    except Exception as e:
        print(f"✗ Failed to install Python: {e}")
        print("Please install manually from https://www.python.org/downloads/")
        sys.exit(1)

def install_python_linux():
    """Install Python on Linux."""
    print("Installing Python via apt (sudo required)...")
    try:
        run("sudo apt update")
        run("sudo apt install -y python3 python3-venv python3-pip")
        print("✓ Python installed")
    except Exception as e:
        print(f"✗ Failed to install Python: {e}")
        sys.exit(1)

def install_python_mac():
    """Install Python on macOS."""
    print("Installing Python (Homebrew required)...")
    try:
        if shutil.which("brew"):
            run("brew install python")
            print("✓ Python installed")
        else:
            print("✗ Homebrew not found")
            print("Please install Homebrew from https://brew.sh")
            sys.exit(1)
    except Exception as e:
        print(f"✗ Failed to install Python: {e}")
        sys.exit(1)

def ensure_python():
    """Ensure Python is installed; install if missing."""
    if python_exists():
        # Get version
        try:
            result = subprocess.run("python --version", shell=True, capture_output=True, text=True)
            print(f"✓ Python found: {result.stdout.strip()}")
        except:
            print("✓ Python found")
        return
    
    print("⚠ Python not detected on system PATH")
    system = platform.system()
    
    if system == "Windows":
        install_python_windows()
    elif system == "Linux":
        install_python_linux()
    elif system == "Darwin":
        install_python_mac()
    else:
        print(f"✗ Unsupported OS: {system}")
        sys.exit(1)

def create_venv():
    """Create virtual environment."""
    if VENV_DIR.exists():
        print(f"✓ Virtual environment already exists at {VENV_DIR}")
        return
    
    print(f"Creating virtual environment at {VENV_DIR}...")
    try:
        run("python -m venv .venv")
        print("✓ Virtual environment created")
    except Exception as e:
        print(f"✗ Failed to create venv: {e}")
        sys.exit(1)

def install_requirements():
    """Install Python dependencies."""
    req_file = WORKSPACE_ROOT / "requirements_phase0.txt"
    
    if not req_file.exists():
        print(f"⚠ {req_file} not found — skipping dependency install")
        return
    
    print(f"Installing Phase 0 dependencies from {req_file}...")
    try:
        # Upgrade pip first
        if platform.system() == "Windows":
            run(".venv\\Scripts\\python -m pip install --upgrade pip")
            run(f".venv\\Scripts\\pip install -r {req_file}")
        else:
            run(".venv/bin/python -m pip install --upgrade pip")
            run(f".venv/bin/pip install -r {req_file}")
        print("✓ Dependencies installed")
    except Exception as e:
        print(f"⚠ Warning during dependency install: {e}")
        print("  You can retry manually later with: pip install -r requirements_phase0.txt")

def configure_vscode():
    """Configure VS Code to use the venv."""
    vscode_dir = WORKSPACE_ROOT / ".vscode"
    vscode_dir.mkdir(exist_ok=True)
    
    settings_file = vscode_dir / "settings.json"
    
    if platform.system() == "Windows":
        python_path = str(VENV_DIR / "Scripts" / "python.exe")
    else:
        python_path = str(VENV_DIR / "bin" / "python3")
    
    # Normalize path for JSON
    python_path = python_path.replace("\\", "/")
    
    settings_json = f"""{{
    "python.defaultInterpreterPath": "{python_path}",
    "python.terminal.activateEnvironment": true,
    "python.analysis.autoImportCompletions": true,
    "python.languageServer": "Pylance",
    "[python]": {{
        "editor.formatOnSave": true,
        "editor.defaultFormatter": "ms-python.python"
    }}
}}
"""
    
    settings_file.write_text(settings_json, encoding="utf-8")
    print(f"✓ VS Code configured: {settings_file}")

def main():
    """Main entry point."""
    print("")
    print("=" * 60)
    print(" Yberion OS Phase 0 - Python Environment Bootstrap")
    print("=" * 60)
    print("")
    
    print(f"Workspace: {WORKSPACE_ROOT}")
    print("")
    
    # Ensure Python
    print("STEP 1: Verify Python Installation")
    print("-" * 60)
    ensure_python()
    print("")
    
    # Create venv
    print("STEP 2: Create Virtual Environment")
    print("-" * 60)
    create_venv()
    print("")
    
    # Install requirements
    print("STEP 3: Install Dependencies")
    print("-" * 60)
    install_requirements()
    print("")
    
    # Configure VS Code
    print("STEP 4: Configure VS Code")
    print("-" * 60)
    configure_vscode()
    print("")
    
    # Success!
    print("=" * 60)
    print(" ✓ Yberion OS Development Environment Ready!")
    print("=" * 60)
    print("")
    print("Next steps:")
    print("  1) Reload VS Code")
    print("     Press: Ctrl+Shift+P → Developer: Reload Window")
    print("")
    print("  2) Select Python interpreter (if not auto-detected)")
    print("     Press: Ctrl+Shift+P → Python: Select Interpreter")
    print("     Choose: ./.venv/Scripts/python.exe (or ./.venv/bin/python3 on Linux)")
    print("")
    print("  3) Run verification tests")
    print("     python test_phase0.py")
    print("")
    print("  4) Launch Yberion OS")
    print("     python yberion_os_main.py")
    print("")
    print("Happy Hyving! 🌟")
    print("")

if __name__ == "__main__":
    main()
