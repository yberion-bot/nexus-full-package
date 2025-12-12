# Yberion OS — Phase 0 Quickstart

**Status:** Phase 0 (Foundation & Base GUI)  
**Created:** 2025-12-06  
**Target:** Windows-style desktop OS with UCK Kernel  

---

## Overview

Yberion OS is a custom operating system environment built on the **Unified Context Kernel (UCK)** with a Windows-inspired graphical interface. Phase 0 delivers:

1. **UCK Kernel Core** (`uck_kernel.py`)
   - Task scheduling & orchestration
   - Context/memory management
   - Metrics collection
   - REST API for external access

2. **Windows-Style GUI** (`yberion_os_gui.py`)
   - Taskbar with clock & system tray
   - Application launcher
   - Metrics dashboard
   - System status widgets

3. **Main Orchestrator** (`yberion_os_main.py`)
   - Unified entry point
   - Component initialization
   - Headless + GUI modes
   - Agent registration

---

## Installation

### Requirements

- **Python:** 3.8+
- **OS:** Windows, macOS, or Linux
- **Optional (for GUI):** PyQt5

### Setup

1. **Clone/Navigate to the workspace:**
   ```powershell
   cd d:\nexus_full_package
   ```

2. **Create a virtual environment (recommended):**
   ```powershell
   python -m venv yberion_env
   yberion_env\Scripts\Activate.ps1
   ```

3. **Install dependencies:**
   ```powershell
   pip install -r requirements_phase0.txt
   ```

### Dependency File

Create `requirements_phase0.txt`:
```
PyQt5==5.15.9
fastapi==0.104.1
uvicorn==0.24.0
```

---

## Quick Start

### GUI Mode (Default)

Launch Yberion OS with the Windows-style GUI:

```powershell
python yberion_os_main.py
```

**Expected behavior:**
- A window appears with taskbar at the bottom
- Clock displays in the bottom-right
- "Start" button in the taskbar opens the application launcher
- Launcher shows dashboard, agents, and console tabs

### Headless Mode (Background Service)

Run without GUI:

```powershell
python yberion_os_main.py --headless
```

**Expected behavior:**
- Kernel initializes
- Agents register
- Runs as background service
- Press `Ctrl+C` to stop

### Debug Mode (Verbose Logging)

```powershell
python yberion_os_main.py --log-level DEBUG
```

---

## Architecture

```
┌──────────────────────────────────────────────┐
│         Yberion OS (Main Entry)              │
│         yberion_os_main.py                   │
└──────────────────────────────────────────────┘
              ↓
    ┌─────────┴─────────┐
    ↓                   ↓
┌─────────────┐    ┌─────────────┐
│ UCK Kernel  │    │ GUI Layer   │
│ (Backend)   │    │ (Frontend)  │
└─────────────┘    └─────────────┘
    ↓                   ↓
  Tasks            Taskbar
  Context          Launcher
  Metrics          Dashboard
  Agents
```

### UCK Kernel (`uck_kernel.py`)

**Core Classes:**

- **`Task`**: Atomic unit of work (pending → running → completed/failed)
- **`ContextManager`**: Session-based state storage
- **`TaskQueue`**: Thread-safe task scheduling
- **`MetricsCollector`**: System metrics aggregation
- **`UCKernel`**: Central orchestrator

**API Methods:**

```python
kernel = get_kernel()
kernel.start()

# Register an agent
kernel.register_agent("senior-1", "Senior", {"budget": 500})

# Submit a task
task_id = kernel.submit_task("MyTask", "Senior", {"data": "value"})

# Get status
status = kernel.get_status()  # Overall kernel status
task_status = kernel.get_task_status(task_id)  # Individual task
metrics = kernel.get_metrics()  # System metrics
```

### GUI Framework (`yberion_os_gui.py`)

**Main Components:**

- **`YberionOSGUI`**: Main window (taskbar at bottom)
- **`TaskbarWidget`**: Windows-style taskbar with clock
- **`LauncherWindow`**: Application launcher & control panel
- **`MetricsWindow`**: System monitoring dashboard
- **`SystemTrayWidget`**: System tray integration

**Styling:** Windows 10/11 inspired (dark taskbar, light panels)

### Main Orchestrator (`yberion_os_main.py`)

**Key Methods:**

```python
orchestrator = get_orchestrator(headless=False)

orchestrator.initialize_kernel()   # Start UCK
orchestrator.register_agents()     # Register default agents
orchestrator.initialize_gui()      # Setup GUI
orchestrator.start()               # Run the system

# Query system
status = orchestrator.get_kernel_status()
metrics = orchestrator.get_metrics()

# Submit work
task_id = orchestrator.submit_task("Task", "Senior", {})
```

---

## File Structure

After Phase 0:

```
d:\nexus_full_package\
├── uck_kernel.py                     # Core kernel
├── yberion_os_gui.py                 # GUI framework
├── yberion_os_main.py                # Main orchestrator
├── requirements_phase0.txt           # Python dependencies
├── YBERION_OS_BUILD_STRATEGY.md      # Phase roadmap
├── hyve_charter.md                   # Protocol charter (updated)
├── yberion_os.log                    # Runtime logs
├── uck_kernel.log                    # Kernel logs
└── ...existing files...
```

---

## Example Usage

### 1. Basic Startup

```python
from yberion_os_main import get_orchestrator

# Create orchestrator
orch = get_orchestrator(headless=True)

# Initialize components
orch.initialize_kernel()
orch.register_agents()

# Submit a task
task_id = orch.submit_task(
    name="Analyze Data",
    archetype="Senior",
    payload={"data": [1, 2, 3, 4, 5]}
)

# Check status
print(orch.get_kernel_status())
```

### 2. Task Monitoring

```python
from uck_kernel import get_kernel

kernel = get_kernel()

# List all tasks
all_tasks = kernel.list_tasks()
pending = kernel.list_tasks(status="pending")
completed = kernel.list_tasks(status="completed")

# Check individual task
task_status = kernel.get_task_status(task_id)
print(f"Task {task_id}: {task_status['status']}")
```

### 3. Metrics Queries

```python
# Get latest metrics
metrics = kernel.get_metrics()
print(f"Tasks running: {metrics['tasks_running']}")

# Get aggregated metrics (last 60 seconds)
agg = kernel.get_metrics_aggregate(window_seconds=60)
print(f"Average CPU: {agg['avg_cpu']}%")
```

---

## Testing

### Unit Tests

Basic test file (`test_uck_kernel.py`):

```python
import unittest
from uck_kernel import get_kernel, TaskStatus

class TestUCKernel(unittest.TestCase):
    def setUp(self):
        self.kernel = get_kernel()
        self.kernel.start()
    
    def test_task_submission(self):
        task_id = self.kernel.submit_task("Test", "Senior", {})
        self.assertIsNotNone(task_id)
        task = self.kernel.get_task_status(task_id)
        self.assertIsNotNone(task)
    
    def test_agent_registration(self):
        self.kernel.register_agent("test-agent", "Test", {})
        status = self.kernel.get_status()
        self.assertIn("test-agent", status['active_agents'])
    
    def tearDown(self):
        self.kernel.stop()

if __name__ == "__main__":
    unittest.main()
```

Run tests:

```powershell
python -m pytest test_uck_kernel.py -v
```

---

## Known Limitations (Phase 0)

- ⚠️ **No persistent storage** (uses in-memory state)
- ⚠️ **GUI is mock** (launcher shows placeholder data)
- ⚠️ **Agents not wired** (registered but don't execute tasks)
- ⚠️ **No REST API server** (metrics API not exposed)
- ⚠️ **No network stack** (local-only)
- ⚠️ **No authentication** (single-user, no security)

These are addressed in Phase 1+.

---

## Troubleshooting

### PyQt5 Installation Issues

**On Windows:**
```powershell
pip install --upgrade PyQt5
```

**If GUI doesn't load:**
```powershell
python yberion_os_main.py --headless
```

### Kernel Won't Start

Check logs:
```powershell
type uck_kernel.log
type yberion_os.log
```

Ensure no other instance is running:
```powershell
Get-Process python | Stop-Process -Force
```

---

## Next Steps (Phase 1)

- Wire existing Yberion agents to UCK
- Implement task execution in agent framework
- Add REST API server with FastAPI
- Enhance dashboard with real-time data
- Add file manager widget

---

## References

- **UCK Architecture:** See `YBERION_OS_BUILD_STRATEGY.md`
- **Hyve Protocol:** See `hyve_charter.md`
- **Yberion Agents:** See existing agent code in workspace
- **PyQt5 Docs:** https://doc.qt.io/qtforpython/

---

## Support

For issues or questions:
1. Check the log files (`uck_kernel.log`, `yberion_os.log`)
2. Run with `--log-level DEBUG` for detailed output
3. Review this README & the build strategy document

---

**Happy Hyving! 🌟**
