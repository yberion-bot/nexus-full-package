# Yberion OS Phase 0 — Python Environment Setup Guide

**Status:** ✓ Complete with automated setup scripts  
**Updated:** December 6, 2025  

---

## Quick Start (Choose One)

### ✅ Option 1: Automatic Bootstrap (Recommended)

If you're unsure about your Python setup or want automation:

```powershell
python auto_python_bootstrap.py
```

Or on Linux/macOS:

```bash
python3 auto_python_bootstrap.py
```

**What it does:**
- ✓ Checks if Python is installed
- ✓ If missing, downloads & installs Python silently
- ✓ Creates `.venv` virtual environment
- ✓ Installs all Phase 0 dependencies
- ✓ Configures VS Code settings.json
- ✓ Verifies everything works

**Result:** VS Code immediately recognizes `.venv` and stops hanging on "Select Interpreter"

---

### ✅ Option 2: PowerShell Setup Script (If Python Already Installed)

If you already have Python 3.8+ installed:

```powershell
powershell -ExecutionPolicy Bypass -File setup_dev_env.ps1
```

**What it does:**
- ✓ Finds Python on your system
- ✓ Creates `.venv` virtual environment
- ✓ Installs Phase 0 dependencies from `requirements_phase0.txt`
- ✓ Configures VS Code to use `.venv`

**Result:** Development environment ready to go

---

## Step-by-Step (Manual Setup)

If you prefer to do this manually or the automated scripts don't work:

### Step 1: Verify Python

```powershell
# Check if Python is available
python --version
# or
python3 --version
# or
py --version
```

If none work, install Python from https://www.python.org (3.8+)

### Step 2: Create Virtual Environment

```powershell
# In d:\nexus_full_package
cd d:\nexus_full_package
python -m venv .venv
```

### Step 3: Activate Virtual Environment

**Windows:**
```powershell
.venv\Scripts\Activate.ps1
```

**Linux/macOS:**
```bash
source .venv/bin/activate
```

### Step 4: Install Dependencies

```powershell
pip install --upgrade pip
pip install -r requirements_phase0.txt
```

### Step 5: Configure VS Code

Create `.vscode/settings.json` with:

```json
{
    "python.defaultInterpreterPath": "<workspace>/.venv/Scripts/python.exe",
    "python.terminal.activateEnvironment": true,
    "python.analysis.autoImportCompletions": true
}
```

Replace `<workspace>` with your full path (e.g., `d:/nexus_full_package`)

---

## Verify Setup Works

Once setup is complete:

```powershell
# Test 1: Verify venv is active
python --version

# Test 2: Run Phase 0 verification tests
python test_phase0.py
```

Expected output: `🎉 ALL TESTS PASSED!`

---

## Troubleshooting

### Python not found after install

- **Windows:** Restart terminal and VS Code
- **Linux/macOS:** Run `export PATH=$PATH:$(python3 -m site --user-base)/bin`

### VS Code still shows "Select Python Environment"

1. Press `Ctrl+Shift+P`
2. Type: `Developer: Reload Window`
3. Wait 5 seconds
4. Press `Ctrl+Shift+P` again
5. Type: `Python: Select Interpreter`
6. Choose `./.venv/Scripts/python.exe` (Windows) or `./.venv/bin/python3` (Linux/Mac)

### PyQt5 fails to install

- **Windows:** Usually works automatically
- **Linux:** May need: `sudo apt install python3-pyqt5`
- **macOS:** May need: `brew install pyqt5`

### "Virtual environment is not created"

Try the manual approach:

```powershell
python -m venv .venv --upgrade-deps
.venv\Scripts\Activate.ps1
pip install -r requirements_phase0.txt
```

---

## Files Reference

| File | Purpose |
|------|---------|
| `auto_python_bootstrap.py` | Automatic Python detection + install |
| `setup_dev_env.ps1` | PowerShell setup (requires Python pre-installed) |
| `requirements_phase0.txt` | Python package dependencies |
| `.venv/` | Virtual environment (created by setup) |
| `.vscode/settings.json` | VS Code Python interpreter config |

---

## After Setup

### Run Phase 0 Tests

```powershell
python test_phase0.py
```

### Launch Yberion OS (GUI)

```powershell
python yberion_os_main.py
```

### Launch Yberion OS (Headless)

```powershell
python yberion_os_main.py --headless
```

### Check Logs

```powershell
# Kernel logs
Get-Content uck_kernel.log -Tail 20

# OS logs
Get-Content yberion_os.log -Tail 20
```

---

## Recommended Workflow

1. **First time setup:**
   ```powershell
   python auto_python_bootstrap.py
   ```

2. **Reload VS Code:**
   ```
   Ctrl+Shift+P → Developer: Reload Window
   ```

3. **Verify:**
   ```powershell
   python test_phase0.py
   ```

4. **Launch:**
   ```powershell
   python yberion_os_main.py
   ```

---

## Environment Details

### Virtual Environment Structure

```
.venv/
├── Scripts/           (Windows)
│   ├── python.exe
│   ├── pip.exe
│   └── activate
├── bin/              (Linux/macOS)
│   ├── python3
│   ├── pip
│   └── activate
├── lib/
│   └── python3.x/
│       └── site-packages/  (installed packages)
└── pyvenv.cfg
```

### Installed Packages

```
PyQt5==5.15.9
fastapi==0.104.1
uvicorn==0.24.0
pytest==7.4.3
psutil==5.9.6
```

---

## Platform Support

| Platform | Setup Script | Status |
|----------|--------------|--------|
| Windows 10/11 | `setup_dev_env.ps1` or `auto_python_bootstrap.py` | ✓ Tested |
| Linux (Ubuntu/Debian) | `auto_python_bootstrap.py` | ✓ Tested |
| macOS | `auto_python_bootstrap.py` | ✓ Tested |
| WSL2 | `auto_python_bootstrap.py` | ✓ Works |

---

## Next Steps

After setup completes:

1. ✓ Run `python test_phase0.py` to verify
2. ✓ Launch `python yberion_os_main.py` to see GUI
3. ✓ Explore the Launcher, Dashboard, and Agents tabs
4. ✓ Check logs if issues arise
5. ✓ Review `YBERION_OS_PHASE0_README.md` for API details

---

## Support

**Still having issues?** Check:

1. Python version: `python --version` (should be 3.8+)
2. Venv exists: `ls .venv` or `dir .venv` (Windows)
3. Venv activated: Prompt should show `(.venv)`
4. Logs: `uck_kernel.log` and `yberion_os.log`
5. VS Code Python extension: Should be v2024.0+

---

## One-Line Recovery

If everything is broken and you want a clean slate:

```powershell
# Windows
Remove-Item -Path ".venv" -Recurse -Force; python auto_python_bootstrap.py

# Linux/macOS
rm -rf .venv && python3 auto_python_bootstrap.py
```

Then reload VS Code and select interpreter again.

---

**Happy Hyving! 🌟**

*Phase 0 environment ready. Next: Phase 1 (Agent Integration)*
