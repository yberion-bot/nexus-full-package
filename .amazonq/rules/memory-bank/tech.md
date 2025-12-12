# Technology Stack

## Programming Languages

### Python 3.8+
Primary development language for all core components.

**Version Requirements**:
- Minimum: Python 3.8
- Recommended: Python 3.10+
- Tested on: Windows 10/11, Linux (Ubuntu/Debian), macOS, WSL2

**Key Libraries**:
- `PyQt5==5.15.9` - GUI framework for Yberion OS
- `fastapi==0.104.1` - REST API framework
- `uvicorn==0.24.0` - ASGI server
- `pytest==7.4.3` - Testing framework
- `psutil==5.9.6` - System monitoring
- `Flask` - Optional API server for file-watcher

### Shell Scripting
- **PowerShell** - Windows automation and setup scripts
- **Bash** - Linux/macOS deployment and Git automation
- **Scheme** - Alternative launcher script (launch_yberion.scm)

### Configuration Languages
- **YAML** - Kubernetes manifests, Helm charts, Docker Compose
- **JSON** - VS Code settings, API responses
- **XML** - Notepad++ configurations, TortoiseGit docs

## Build Systems & Dependencies

### Python Environment Management

**Virtual Environment**:
```powershell
# Automatic setup (recommended)
python auto_python_bootstrap.py

# Manual setup
python -m venv .venv
.venv\Scripts\Activate.ps1  # Windows
source .venv/bin/activate   # Linux/macOS
pip install -r requirements_phase0.txt
```

**Dependency Management**:
- `requirements_phase0.txt` - Phase 0 dependencies
- `pip` - Package installer
- Auto-upgrade pip during bootstrap

### Container Orchestration

**Docker**:
- Version: Docker Compose v3.9+
- Files: `docker-compose.yml`, `docker-compose.ollama.yml`
- Entry point: `entrypoint.sh`

**Kubernetes**:
- Manifests: `k8s/deployment.yaml`, `k8s/service.yaml`, `k8s/hpa.yaml`
- Helm Chart: `chart/Chart.yaml`, `chart/values.yaml`
- Templates: `chart/templates/*.yaml`

## Development Commands

### Environment Setup

**Automated Bootstrap**:
```powershell
# Windows
python auto_python_bootstrap.py

# Linux/macOS
python3 auto_python_bootstrap.py
```

**Manual Setup (PowerShell)**:
```powershell
powershell -ExecutionPolicy Bypass -File setup_dev_env.ps1
```

**Verify Installation**:
```powershell
python --version
python test_phase0.py
```

### Running the Application

**Yberion OS (GUI Mode)**:
```powershell
python yberion_os_main.py
```

**Yberion OS (Headless Mode)**:
```powershell
python yberion_os_main.py --headless
```

**UCK Kernel with Flask API**:
```powershell
python hyve_vm_full_runnable\vscode_uck_starter.py
```

**Direct Kernel Launch**:
```powershell
python hyve_vm_full_runnable\main.py
```

### Testing & Validation

**Run Phase 0 Tests**:
```powershell
python test_phase0.py
```

**Expected Output**: `🎉 ALL TESTS PASSED!`

**Run pytest Suite**:
```powershell
pytest
```

**Secret Scanning**:
```powershell
python hyve_vm_full_runnable\scripts\scan_secrets.py
```

### Docker Operations

**Build and Run**:
```bash
docker-compose up --build
```

**With Ollama Integration**:
```bash
docker-compose -f docker-compose.ollama.yml up
```

**Stop Services**:
```bash
docker-compose down
```

### Kubernetes Deployment

**Apply Manifests**:
```bash
kubectl apply -f k8s/
```

**Helm Install**:
```bash
helm install yberion-os ./chart
```

**Check Status**:
```bash
kubectl get pods
kubectl get svc
kubectl get hpa
```

**Helm Upgrade**:
```bash
helm upgrade yberion-os ./chart
```

### Git Operations

**Install Pre-commit Hook**:
```bash
./hyve_vm_full_runnable/scripts/install_precommit_hook.sh
```

**Scan for Secrets**:
```bash
python hyve_vm_full_runnable/scripts/scan_secrets.py
```

**Scrub History (Remove Secrets)**:
```bash
./hyve_vm_full_runnable/scripts/scrub_history.sh <repo-url> --paths id_rsa,private.key
```

**GitHub API Push**:
```bash
export GITHUB_TOKEN="<token>"
python hyve_vm_full_runnable/scripts/github_api_push.py \
  --repo yberion-bot/yberion \
  --branch main \
  --path README.md \
  --file README.md \
  --message "Update" \
  --tag "v1.0"
```

**Fetch Repo Data**:
```bash
python hyve_vm_full_runnable/scripts/fetch_repo_data.py \
  --repo yberion-bot/yberion \
  --output repo_data.json
```

### Benchmarking

**Run Benchmark Client**:
```bash
python bench/bench_client.py
```

**Benchmark Script**:
```bash
./bench/run_bench.sh
```

### Logging & Monitoring

**View Kernel Logs**:
```powershell
Get-Content uck_kernel.log -Tail 20
```

**View OS Logs**:
```powershell
Get-Content yberion_os.log -Tail 20
```

**Real-time Log Monitoring**:
```powershell
Get-Content uck_kernel.log -Wait
```

### API Endpoints (Flask/FastAPI)

**Check Status**:
```bash
curl http://127.0.0.1:5000/status
```

**Read Visual Code**:
```bash
curl http://127.0.0.1:5000/visual_code
```

**Append to Visual Code**:
```bash
echo "// new line" | curl -X POST --data-binary @- http://127.0.0.1:5000/visual_code
```

**Replace Visual Code**:
```bash
echo "// full replacement" | curl -X POST --data-binary @- "http://127.0.0.1:5000/visual_code?mode=replace"
```

**Create Tag**:
```bash
echo "// tagged line" | curl -X POST --data-binary @- "http://127.0.0.1:5000/visual_code?tag=true"
```

## IDE Configuration

### VS Code Settings
Location: `.vscode/settings.json`

```json
{
    "python.defaultInterpreterPath": "<workspace>/.venv/Scripts/python.exe",
    "python.terminal.activateEnvironment": true,
    "python.analysis.autoImportCompletions": true
}
```

**Reload Window**:
- Press `Ctrl+Shift+P`
- Type: `Developer: Reload Window`

**Select Interpreter**:
- Press `Ctrl+Shift+P`
- Type: `Python: Select Interpreter`
- Choose `./.venv/Scripts/python.exe`

## Platform Support

| Platform | Status | Setup Script |
|----------|--------|--------------|
| Windows 10/11 | ✓ Tested | `setup_dev_env.ps1`, `auto_python_bootstrap.py` |
| Linux (Ubuntu/Debian) | ✓ Tested | `auto_python_bootstrap.py` |
| macOS | ✓ Tested | `auto_python_bootstrap.py` |
| WSL2 | ✓ Works | `auto_python_bootstrap.py` |

## Troubleshooting Commands

**Clean Virtual Environment**:
```powershell
# Windows
Remove-Item -Path ".venv" -Recurse -Force
python auto_python_bootstrap.py

# Linux/macOS
rm -rf .venv
python3 auto_python_bootstrap.py
```

**Check Python Path**:
```powershell
where python
which python3
```

**Verify Dependencies**:
```powershell
pip list
pip show PyQt5 fastapi uvicorn pytest psutil
```

**Test Import**:
```powershell
python -c "import PyQt5; import fastapi; import pytest; print('All imports OK')"
```
