# 🚀 Yberion OS — Quick Start Guide

## Install & Setup (One-Time)

```powershell
cd D:\nexus_full_package
python auto_python_bootstrap.py
```

Or if Python is already installed:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements_phase0.txt
```

---

## Launch Options

### 1️⃣ GUI Mode (Recommended)
```powershell
python yberion_os_main.py
```
Or use the launcher:
```powershell
./launch_yberion_os.ps1
```

**What You'll See:**
- Black desktop window with Windows-style taskbar
- Clock on the right
- "🪟 Start" button on the left
- Green status light saying "● Online"

**Try This:**
1. Click **Start** button
2. Click **▶ Start Task**
3. Watch the **Console** tab fill with task logs in real time

---

### 2️⃣ Headless Mode (Background Service)
```powershell
python yberion_os_main.py --headless
```

Or with advanced options:
```powershell
./launch_yberion_os.ps1 -Headless -LogLevel DEBUG
```

**What Happens:**
- No GUI window
- All systems run in background
- Check logs: `Get-Content yberion_os.log -Tail 50`
- Press Ctrl+C to stop

---

### 3️⃣ Debug Mode (Verbose Logging)
```powershell
python yberion_os_main.py --log-level DEBUG
```

---

## Test Everything

```powershell
python test_phase0.py
```

Expected output:
```
TEST 1: Import Verification
  ✓ uck_kernel imported successfully
  ✓ yberion_os_gui imported successfully (PyQt5 available)
  ✓ yberion_os_main imported successfully

TEST 2: UCK Kernel Functionality
  ✓ Agents registered
  ✓ Task submitted
  ✓ Kernel status: 1 tasks, 2 agents

TEST 3: Orchestrator Functionality
  ✓ Orchestrator created
  ✓ Kernel initialized
  ✓ 4 agents registered
  ✓ BootOrchestrator boot sequence complete

TEST 4: GUI Components (Import Only)
  ✓ PyQt5 is available
  ✓ GUI components can be imported

RESULT: 4/4 tests passed ✅
```

---

## Understanding the GUI

### Taskbar (Bottom)
```
[🪟 Start]  <spacer>  [HH:MM:SS]  [● Online — Agents: 4 Tasks: 0]
```
- **Start button:** Opens launcher
- **Clock:** Real-time system clock
- **Status:** Shows online status + live agent/task counts

### Launcher Panels (Click Start → Launcher)

#### Dashboard Tab
- System overview (kernel status, agents, tasks)

#### Agents Tab
- Table of all registered agents (Senior, Junior, Sentinel, GitAgent)
- Shows archetype and current status

#### Console Tab
- **Live task execution log**
- Timestamps, task IDs, status (submitted/running/completed/failed)
- Real-time updates every second

### Metrics Window (Click Metrics Button)
- CPU/Memory usage
- Task counters (running/completed)
- System uptime

---

## Submit Your First Task

1. **Launch GUI:** `python yberion_os_main.py`
2. **Click Start** → Launcher opens
3. **Click "▶ Start Task"** → Console shows:
   ```
   [HH:MM:SS] Submitted task <8-char-id>
   ```
4. **Watch console** → Within 1-2 seconds:
   ```
   [HH:MM:SS] ▶ Task <id> (GUI Task): running
   [HH:MM:SS] ✓ Task <id> completed: {'core': 'small_cpu', 'result': 'ok:...', ...}
   ```

---

## Log Files

### Main Logs
- `yberion_os.log` — Orchestrator + boot + bridge logs
- `uck_kernel.log` — Kernel + task worker + agent logs

### View Latest Logs
```powershell
Get-Content yberion_os.log -Tail 100      # Last 100 lines
Get-Content uck_kernel.log -Tail 100
```

### Clear Old Logs
```powershell
Remove-Item yberion_os.log, uck_kernel.log
```

---

## Common Commands

| Task | Command |
|------|---------|
| Launch GUI | `python yberion_os_main.py` |
| Launch Headless | `python yberion_os_main.py --headless` |
| Debug Mode | `python yberion_os_main.py --log-level DEBUG` |
| Run Tests | `python test_phase0.py` |
| Check Logs | `Get-Content yberion_os.log -Tail 50` |
| Activate venv | `.venv\Scripts\Activate.ps1` |

---

## System Architecture (For Context)

```
GUI (PyQt5)
  ↓
Orchestrator (yberion_os_main.py)
  ├─ UCK Kernel (task scheduling)
  │  ├─ Task Queue (non-blocking worker threads)
  │  ├─ Agent Registry (Senior/Junior/Sentinel/GitAgent)
  │  └─ LLM Cores (big_cpu/small_cpu/gpu)
  ├─ Boot Orchestrator
  │  ├─ Shell Adapters (Windows/Linux/Mac/Debian)
  │  └─ LLM Core Initialization
  └─ Task Progress Bridge
     └─ Real-time GUI updates (1 sec polling)
```

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| **Python not found** | Run `python auto_python_bootstrap.py` or install from python.org |
| **PyQt5 missing** | `pip install PyQt5==5.15.9` |
| **GUI doesn't appear** | Check logs: `Get-Content yberion_os.log -Tail 50` |
| **Tasks don't execute** | Check if kernel started: search logs for "UCKernel started" |
| **Console shows old logs** | Clear logs: `Remove-Item uck_kernel.log yberion_os.log` |
| **High CPU usage** | Reduce task count or lower polling interval |

---

## Next Steps

### For Users
- Try submitting multiple tasks (click "Start Task" several times)
- Monitor the console for parallel execution
- Check metrics to see live agent/task counts
- Run in headless mode for background operation

### For Developers
- See `YBERION_OS_PHASE0_COMPLETE.md` for architecture details
- Read `YBERION_OS_BUILD_STRATEGY.md` for Phase 1 roadmap
- Check `test_phase0.py` for code examples
- Review `uck_kernel.py` for kernel API

---

## File Organization

```
D:\nexus_full_package\
├── launch_yberion_os.ps1      ← Use this to launch
├── launch_yberion_os.bat      ← Or this on Windows
├── yberion_os_main.py          ← Main entry point
├── uck_kernel.py               ← Kernel core
├── yberion_os_gui.py           ← GUI framework
├── boot_orchestrator.py        ← Initialization
├── task_progress_bridge.py     ← Live monitoring
├── llm_sockets.py              ← LLM stubs
├── shells/                     ← Platform adapters
├── .venv/                      ← Python environment
├── test_phase0.py              ← Test suite
├── yberion_os.log              ← Runtime logs (auto)
└── uck_kernel.log              ← Kernel logs (auto)
```

---

## Success Checklist

After launching, verify:
- [ ] Black window appears (GUI)
- [ ] Taskbar shows at bottom with clock
- [ ] "● Online" status visible
- [ ] Click Start → Launcher opens
- [ ] Console tab shows logs
- [ ] Click "Start Task" → Console updates
- [ ] Task completes within 1-2 seconds
- [ ] Multiple tasks run in parallel

**All checked?** You're good to go! 🎉

---

## Support

- **Tests failing?** Run `python test_phase0.py` and check output
- **Need details?** See `YBERION_OS_FINAL_STATUS.md`
- **Want architecture?** Read `YBERION_OS_BUILD_STRATEGY.md`
- **Check logs:** Both `yberion_os.log` and `uck_kernel.log`

---

**Ready to explore Yberion OS? Launch it now!** 🚀

```powershell
python yberion_os_main.py
```

**Enjoy your new OS cockpit!** 🌟
