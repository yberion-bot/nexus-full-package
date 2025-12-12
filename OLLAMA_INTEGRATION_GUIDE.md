# 🚀 Ollama Integration Guide for Yberion OS

**Status:** Phase 1.1 Implementation Complete ✅  
**Tests:** 18/18 Passing  
**Date:** December 6, 2025

---

## Overview

Yberion OS now supports **real local LLM inference via Ollama**, replacing the stub cores with actual model execution. This guide walks you through:

1. Installing Ollama
2. Pulling models
3. Starting the Ollama service
4. Running Yberion OS with real LLM cores
5. Testing end-to-end

---

## Part 1: Install Ollama

### Windows

1. **Download:** Visit https://ollama.ai and click "Download for Windows"
2. **Install:** Run the installer and follow prompts
3. **Verify:**
   ```powershell
   ollama --version
   ```

### macOS

```bash
brew install ollama
```

### Linux (Ubuntu/Debian)

```bash
curl https://ollama.ai/install.sh | sh
```

---

## Part 2: Pull Models

Ollama models are downloaded on-demand. Recommended models for Yberion OS:

### Model Selection

| Model | Size | Speed | Quality | Best For |
|-------|------|-------|---------|----------|
| `llama2` | 3.8 GB | Medium | Good | Senior agent (general tasks) |
| `neural-chat` | 2.7 GB | Fast | Good | Junior agent (simple tasks) |
| `mistral` | 2.6 GB | Very Fast | Good | Sentinel (analysis) |
| `phi` | 1.5 GB | Very Fast | Fair | Testing/lightweight |

### Pull Models

```powershell
# Terminal 1: Pull the models (one at a time or in parallel)
ollama pull llama2
ollama pull neural-chat
ollama pull mistral

# Verify models downloaded
ollama list
```

**Expected Output:**
```
NAME                 ID              SIZE      MODIFIED
llama2               369413abf35c    3.8 GB    2 minutes ago
neural-chat          5d0d8864d7eb    2.7 GB    1 minute ago
mistral              613a7461a580    2.6 GB    just now
```

**Time to Download:** 5-10 minutes on typical broadband (3.8 GB total)

---

## Part 3: Start Ollama Service

### Windows (GUI)

Once installed, Ollama appears as a system tray app. It starts automatically.

**To verify it's running:**
```powershell
curl http://localhost:11434/api/tags
```

Expected response (in JSON format):
```json
{
  "models": [
    {"name": "llama2:latest", "size": 3800000000},
    {"name": "neural-chat:latest", "size": 2700000000}
  ]
}
```

### Windows (Command Line)

If not running, manually start:
```powershell
ollama serve
```

This runs in the foreground. Keep this terminal open.

### macOS / Linux

```bash
# Start server (foreground)
ollama serve

# Or run as background service
# macOS: launchctl start com.ollama.ollama
# Linux: sudo systemctl start ollama
```

---

## Part 4: Configure Yberion OS

### 1. Edit `llm_config.json`

Located in your Yberion OS directory:

```json
{
  "backends": {
    "ollama": true,
    "openai": false,
    "claude": false
  },
  "ollama": {
    "api_url": "http://localhost:11434",
    "timeout": 60,
    "max_retries": 3,
    "models": {
      "senior": "llama2",
      "junior": "neural-chat",
      "sentinel": "mistral",
      "gitAgent": "neural-chat"
    },
    "stream": false
  },
  "routing": {
    "senior": "ollama_big",
    "junior": "ollama_small",
    "sentinel": "ollama_mid",
    "gitAgent": "ollama_small"
  }
}
```

**Key Settings:**
- `api_url`: Ollama server address (default localhost:11434)
- `timeout`: Seconds to wait for response (increase if models are slow)
- `models`: Maps agent archetype → Ollama model name
- `routing`: Maps archetype → core identifier

### 2. Verify Configuration

```powershell
python -c "from llm_backends.config import LLMConfig; cfg = LLMConfig.from_file('llm_config.json'); print(cfg)"
```

---

## Part 5: Run Yberion OS with Ollama

### Step 1: Ensure Ollama is Running

```powershell
# In a separate terminal, verify Ollama is accessible
curl http://localhost:11434/api/tags
```

### Step 2: Launch Yberion OS

```powershell
cd D:\nexus_full_package
python yberion_os_main.py
```

**You should see:**
```
[2025-12-06 20:40:10] UCK [INFO]: BootOrchestrator: Initializing Ollama cores at http://localhost:11434
[2025-12-06 20:40:10] UCK [INFO]: BootOrchestrator: Ollama cores initialized successfully
[2025-12-06 20:40:11] UCK [INFO]: LLMCoreManager: registered core 'ollama_big' (OllamaLLMCore(...))
[2025-12-06 20:40:11] UCK [INFO]: LLMCoreManager: registered core 'ollama_small' (OllamaLLMCore(...))
[2025-12-06 20:40:11] UCK [INFO]: LLMCoreManager: registered core 'ollama_mid' (OllamaLLMCore(...))
```

### Step 3: GUI Launches

- Black desktop window appears
- Taskbar at bottom
- "● Online" status
- 3 LLM cores initialized and ready

---

## Part 6: Test Real LLM Execution

### Option A: GUI Testing

1. **Click Start button** → Launcher opens
2. **Click "▶ Start Task"** → Console shows:
   ```
   [HH:MM:SS] Submitted task <id>
   [HH:MM:SS] ▶ Task <id> (GUI Task): running
   [HH:MM:SS] Waiting for ollama_small...
   [HH:MM:SS] ✓ Task <id> completed: {
     "result": "Task executed successfully...",
     "tokens_used": 42,
     "latency_seconds": 3.21,
     "model": "neural-chat",
     "core_id": "ollama_small"
   }
   ```

3. **Expected behavior:**
   - First task takes 3-10 seconds (model inference)
   - Response contains actual LLM output
   - Tokens and latency measured
   - Multiple tasks run in parallel

### Option B: Direct Test

```powershell
python -c "
from llm_backends.ollama_core import OllamaLLMCore

core = OllamaLLMCore(
    core_id='test',
    model='neural-chat',
    api_url='http://localhost:11434'
)

result = core.execute_task({
    'task_id': 'test-001',
    'input': 'What is 2+2?',
    'archetype': 'junior'
})

print(f\"Result: {result['result']}\")
print(f\"Tokens: {result['tokens_used']}\")
print(f\"Latency: {result['latency_seconds']}s\")
"
```

Expected output:
```
Result: The sum of 2 + 2 is 4.
Tokens: 8
Latency: 2.43s
```

### Option C: Run Integration Tests

```powershell
python test_ollama_integration.py
```

Expected: **18/18 tests passing**

---

## Part 7: Architecture Overview

### Core Hierarchy

```
Yberion OS
├── UCKernel
│   └── LLMCoreManager
│       ├── OllamaLLMCore (ollama_big) → llama2
│       ├── OllamaLLMCore (ollama_small) → neural-chat
│       └── OllamaLLMCore (ollama_mid) → mistral
│           ↓
│       HTTP Requests
│           ↓
│       Ollama Server (localhost:11434)
│           ↓
│       Local Models (llama2, neural-chat, mistral)
```

### Task Routing

```
Task Submitted
    ↓
Kernel reads archetype (senior/junior/sentinel/gitAgent)
    ↓
LLMCoreManager selects core based on routing rules
    ↓
OllamaLLMCore.execute_task() calls Ollama API
    ↓
Model inference (GPU or CPU)
    ↓
Result returned with tokens + latency
```

---

## Part 8: Performance Tuning

### Reduce Memory Usage

Edit `llm_config.json`:
```json
{
  "ollama": {
    "models": {
      "senior": "phi",        // Smaller model (1.5 GB)
      "junior": "phi",
      "sentinel": "phi"
    }
  }
}
```

Restart Ollama and Yberion OS.

### Increase Timeout for Slow Hardware

```json
{
  "ollama": {
    "timeout": 120    // 120 seconds instead of 60
  }
}
```

### Monitor Ollama Performance

```powershell
# Check Ollama status
curl http://localhost:11434/api/tags | ConvertFrom-Json | ForEach-Object { $_.models }

# Get loaded models
curl http://localhost:11434/api/ps | ConvertFrom-Json
```

---

## Part 9: Troubleshooting

| Issue | Solution |
|-------|----------|
| **Connection refused** | Ensure Ollama running: `ollama serve` |
| **Model not found** | Pull model: `ollama pull llama2` |
| **Slow execution** | Use smaller model (phi) or increase timeout |
| **High memory** | Reduce concurrent tasks or use smaller models |
| **Port 11434 in use** | Stop other Ollama instances or use different port |
| **CUDA errors** | Check GPU drivers (`nvidia-smi`), fallback to CPU |

---

## Part 10: Advanced: Using Different Models

### Pull More Models

```powershell
ollama pull falcon
ollama pull orca-mini
ollama pull zephyr
```

### Update Routing

Edit `llm_config.json`:
```json
{
  "models": {
    "senior": "falcon",
    "junior": "orca-mini",
    "sentinel": "zephyr",
    "gitAgent": "orca-mini"
  }
}
```

Restart:
```powershell
# Stop current Yberion OS (Ctrl+C)
# Restart
python yberion_os_main.py
```

---

## Part 11: Next Steps

### Immediate
- [ ] Install Ollama
- [ ] Pull models (llama2, neural-chat, mistral)
- [ ] Run `ollama serve`
- [ ] Launch Yberion OS: `python yberion_os_main.py`
- [ ] Test: Click Start Task and watch real LLM execution

### Short Term (Phase 1b)
- [ ] Add REST API for external task submission
- [ ] Implement WebSocket for live streaming
- [ ] Add SQLite persistence

### Medium Term (Phase 1c)
- [ ] Rich dashboard with real-time charts
- [ ] Agent performance analytics
- [ ] Task templates and presets

### Long Term (Phase 1d)
- [ ] Multi-platform packaging (Docker, EXE, DMG)
- [ ] Remote LLM support (OpenAI, Claude)
- [ ] Multi-user authentication and isolation

---

## Part 12: Performance Expectations

### Single Task (neural-chat on modern CPU)
- **Time:** 2-5 seconds
- **Tokens:** 20-100
- **Memory:** ~2.7 GB (model loaded)

### 5 Concurrent Tasks
- **Time:** 5-15 seconds (queued)
- **Memory:** ~5.4 GB (if both models loaded)
- **GPU:** Significantly faster on NVIDIA/AMD

### 100 Tasks Over 1 Hour
- **Throughput:** 1-2 tasks/sec
- **Total Time:** ~50-100 minutes
- **Memory:** Stable at 2.7-3.5 GB

---

## Support & Resources

| Resource | Link |
|----------|------|
| **Ollama Docs** | https://ollama.ai |
| **Model Zoo** | https://ollama.ai/library |
| **Yberion Logs** | `yberion_os.log`, `uck_kernel.log` |
| **API Reference** | See `llm_backends/ollama_core.py` |

---

## Verification Checklist

After setup, verify:

- [ ] Ollama installed and running: `ollama --version`
- [ ] Models downloaded: `ollama list` (shows 3+ models)
- [ ] Yberion OS starts: `python yberion_os_main.py`
- [ ] Log shows "Ollama cores initialized successfully"
- [ ] GUI starts with "● Online" status
- [ ] Start Task runs and completes in < 10 seconds
- [ ] Console shows real LLM output, tokens, and latency
- [ ] Tests pass: `python test_ollama_integration.py` → 18/18

**All checked?** 🎉 You now have a fully operational Yberion OS with real LLM inference!

---

## Architecture Diagram

```
┌─────────────────────────────────────────────────────┐
│           Yberion OS GUI (PyQt5)                    │
│  Click "Start Task" → Launcher → Task submitted    │
└────────────────────┬────────────────────────────────┘
                     │
┌────────────────────v────────────────────────────────┐
│           UCK Kernel (Orchestrator)                 │
│  • Task queue                                       │
│  • Agent registry                                   │
│  • LLMCoreManager (routing logic)                   │
└────────────────────┬────────────────────────────────┘
                     │
┌────────────────────v────────────────────────────────┐
│         LLM Core Manager (Intelligent Routing)      │
│  ┌─────────────────────────────────────────────┐   │
│  │ Select Core Based On:                       │   │
│  │ 1. Explicit preference (if provided)        │   │
│  │ 2. Routing rule for archetype               │   │
│  │ 3. Fallback to any healthy core             │   │
│  └─────────────────────────────────────────────┘   │
└────────┬──────────────┬──────────────┬──────────────┘
         │              │              │
    ┌────v──┐      ┌────v──┐      ┌────v──┐
    │Ollama │      │Ollama │      │Ollama │
    │  Big  │      │ Small │      │  Mid  │
    │ llama2│      │neural-│      │mistral│
    │       │      │ chat  │      │       │
    └────┬──┘      └────┬──┘      └────┬──┘
         │              │              │
         └──────────────┬──────────────┘
                        │
              ┌─────────v─────────┐
              │  HTTP Request to  │
              │ Ollama API Server │
              │ (localhost:11434) │
              └─────────┬─────────┘
                        │
              ┌─────────v─────────┐
              │   LLM Inference   │
              │  (llama2/mistral/ │
              │   neural-chat)    │
              │                   │
              │ GPU: ~500ms       │
              │ CPU: 2-5s         │
              └─────────┬─────────┘
                        │
              ┌─────────v─────────┐
              │  Response JSON    │
              │  • tokens_used    │
              │  • latency_sec    │
              │  • model_name     │
              │  • result_text    │
              └─────────┬─────────┘
                        │
              ┌─────────v─────────┐
              │  GUI Console      │
              │  Display Result   │
              │  & Update Status  │
              └───────────────────┘
```

---

**Phase 1.1 Complete!** 🎉 Your Yberion OS now runs real LLMs locally.

Next: Phase 1b (REST API) or Phase 1c (Rich Dashboard)

