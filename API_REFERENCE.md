# Yberion OS REST API - v1.0 Reference

**Phase 1b: API-First External Orchestration**  
**Status:** Complete & Ready for Testing  
**Last Updated:** December 6, 2025  

---

## Quick Start

### Starting the API Server

```bash
# Install FastAPI and dependencies
pip install fastapi uvicorn python-socketio

# Start the server
python -m uvicorn api_server.main:app --host 0.0.0.0 --port 8000 --reload
```

The API will be available at:
- **API Base:** `http://localhost:8000`
- **OpenAPI Docs:** `http://localhost:8000/docs`
- **ReDoc:** `http://localhost:8000/redoc`

### First Request

```bash
# Check system health
curl http://localhost:8000/api/v1/system/health

# List available cores
curl http://localhost:8000/api/v1/cores

# Submit a task
curl -X POST http://localhost:8000/api/v1/tasks/submit \
  -H "Content-Type: application/json" \
  -d '{
    "name": "analyze_code",
    "archetype": "senior",
    "payload": {"input": "def hello(): pass"},
    "priority": 5,
    "timeout": 300
  }'
```

---

## API Overview

### Base URL
```
http://localhost:8000/api/v1
```

### Authentication
Currently: **None** (v1.0)  
Planned for v1.1: API key + Rate limiting

### Response Format
All endpoints return JSON with consistent structure:

```json
{
  "data": { /* endpoint-specific data */ },
  "timestamp": "2025-12-06T10:30:45Z"
}
```

Error responses:
```json
{
  "error": "error_code",
  "detail": "Human-readable error message",
  "status_code": 404,
  "timestamp": "2025-12-06T10:30:45Z",
  "request_id": "req_12345"
}
```

---

## Endpoints by Category

### 📋 Task Management (`/tasks`)

#### POST /tasks/submit
Submit a new task for execution.

```bash
curl -X POST http://localhost:8000/api/v1/tasks/submit \
  -H "Content-Type: application/json" \
  -d '{
    "name": "analyze_code",
    "archetype": "senior",
    "payload": {
      "input": "def hello(): pass",
      "analysis_type": "complexity"
    },
    "priority": 5,
    "timeout": 300,
    "llm_core": null
  }'
```

**Request Fields:**
| Field | Type | Required | Description |
|-------|------|----------|-------------|
| name | string | Yes | Task identifier |
| archetype | string | Yes | One of: senior, junior, sentinel, gitAgent |
| payload | object | Yes | Task input data |
| priority | integer | No | 1-10, default 5 |
| timeout | integer | No | Seconds, default 300 |
| llm_core | string | No | Explicit core ID (optional) |

**Response (202 Accepted):**
```json
{
  "task_id": "task_abc123xyz",
  "name": "analyze_code",
  "status": "queued",
  "progress": 0,
  "archetype": "senior",
  "created_at": "2025-12-06T10:30:45Z",
  "metrics": {
    "tokens_used": 0,
    "latency_ms": 0
  }
}
```

---

#### GET /tasks/{task_id}
Get task status and metadata.

```bash
curl http://localhost:8000/api/v1/tasks/task_abc123xyz
```

**Response (200 OK):**
```json
{
  "task_id": "task_abc123xyz",
  "name": "analyze_code",
  "status": "executing",
  "progress": 65,
  "archetype": "senior",
  "llm_core": "ollama_big",
  "created_at": "2025-12-06T10:30:45Z",
  "started_at": "2025-12-06T10:30:50Z",
  "completed_at": null,
  "metrics": {
    "tokens_used": 245,
    "latency_ms": 2340
  }
}
```

**Task Status Values:**
- `queued` — Waiting to execute
- `executing` — Currently running
- `completed` — Successfully finished
- `failed` — Error during execution
- `cancelled` — User cancelled

---

#### GET /tasks/{task_id}/result
Get task output/result.

```bash
curl http://localhost:8000/api/v1/tasks/task_abc123xyz/result
```

**Response (200 OK, if completed):**
```json
{
  "task_id": "task_abc123xyz",
  "status": "completed",
  "result": "The code defines a simple function...",
  "error": null,
  "execution_time_ms": 5230,
  "tokens_used": 512,
  "model_used": "llama2",
  "completed_at": "2025-12-06T10:31:12Z"
}
```

**Errors:**
- `404` — Task not found
- `400` — Task not completed yet

---

#### GET /tasks
List all tasks with pagination and filtering.

```bash
# Get first 50 tasks
curl http://localhost:8000/api/v1/tasks?skip=0&limit=50

# Filter by status
curl http://localhost:8000/api/v1/tasks?status=completed

# Filter by archetype
curl http://localhost:8000/api/v1/tasks?archetype=senior

# Filter by creation time
curl http://localhost:8000/api/v1/tasks?created_after=2025-12-06T10:00:00Z
```

**Query Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| skip | int | Records to skip (default: 0) |
| limit | int | Max records (default: 50, max: 100) |
| status | string | Filter: queued, executing, completed, failed, cancelled |
| archetype | string | Filter: senior, junior, sentinel, gitAgent |
| created_after | datetime | ISO 8601 format |

**Response (200 OK):**
```json
{
  "tasks": [
    { /* task objects */ }
  ],
  "total": 247,
  "skip": 0,
  "limit": 50
}
```

---

#### POST /tasks/{task_id}/cancel
Cancel a queued or executing task.

```bash
curl -X POST http://localhost:8000/api/v1/tasks/task_abc123xyz/cancel
```

**Response (200 OK):**
```json
{
  "task_id": "task_abc123xyz",
  "name": "analyze_code",
  "status": "cancelled",
  "cancelled_at": "2025-12-06T10:31:15Z"
}
```

**Errors:**
- `404` — Task not found
- `400` — Cannot cancel completed/failed/cancelled task

---

### 🔧 Core Management (`/cores`)

#### GET /cores
List all LLM cores.

```bash
curl http://localhost:8000/api/v1/cores
```

**Response (200 OK):**
```json
{
  "cores": [
    {
      "core_id": "ollama_big",
      "type": "ollama",
      "model": "llama2",
      "status": "healthy",
      "metrics": {
        "tasks_executed": 42,
        "tasks_failed": 1,
        "success_rate": 97.6,
        "total_tokens_processed": 15234,
        "avg_latency_ms": 2100,
        "uptime_seconds": 3600
      }
    }
  ],
  "total": 3
}
```

**Core Status Values:**
- `healthy` — Operational
- `degraded` — Issues but still working
- `offline` — Not responding

---

#### GET /cores/{core_id}
Get specific core details.

```bash
curl http://localhost:8000/api/v1/cores/ollama_big
```

---

#### GET /cores/{core_id}/health
Health check a specific core.

```bash
curl http://localhost:8000/api/v1/cores/ollama_big/health
```

**Response (200 OK):**
```json
{
  "healthy": true,
  "response_time_ms": 45,
  "timestamp": "2025-12-06T10:31:00Z"
}
```

---

#### GET /cores/health/all
Health check all cores.

```bash
curl http://localhost:8000/api/v1/cores/health/all
```

**Response (200 OK):**
```json
{
  "all_healthy": true,
  "cores_healthy": 3,
  "cores_total": 3,
  "timestamp": "2025-12-06T10:31:00Z",
  "checks": [
    {
      "core_id": "ollama_big",
      "healthy": true,
      "response_time_ms": 45
    }
  ]
}
```

---

#### GET /cores/metrics/aggregated
Aggregated metrics across all cores.

```bash
curl http://localhost:8000/api/v1/cores/metrics/aggregated
```

**Response (200 OK):**
```json
{
  "total_tasks": 131,
  "total_successes": 129,
  "total_failures": 2,
  "success_rate": 98.5,
  "total_tokens_processed": 23626,
  "avg_latency_ms": 1650,
  "uptime_seconds": 7200,
  "cores_healthy": 3,
  "cores_total": 3
}
```

---

### 🧭 Routing Management (`/routing`)

#### GET /routing/rules
Get current routing configuration.

```bash
curl http://localhost:8000/api/v1/routing/rules
```

**Response (200 OK):**
```json
{
  "rules": {
    "senior": "ollama_big",
    "junior": "ollama_small",
    "sentinel": "ollama_mid",
    "gitAgent": "ollama_small"
  },
  "fallback_strategy": "healthy_first"
}
```

---

#### PUT /routing/rules
Update routing rules.

```bash
curl -X PUT http://localhost:8000/api/v1/routing/rules \
  -H "Content-Type: application/json" \
  -d '{
    "rules": {
      "senior": "ollama_big",
      "junior": "ollama_mid",
      "sentinel": "ollama_big"
    }
  }'
```

---

#### POST /routing/test
Test routing decision for hypothetical task.

```bash
curl -X POST http://localhost:8000/api/v1/routing/test \
  -H "Content-Type: application/json" \
  -d '{
    "archetype": "senior",
    "core_preference": null
  }'
```

**Response (200 OK):**
```json
{
  "selected_core": "ollama_big",
  "reason": "archetype_routing_rule",
  "core_healthy": true,
  "estimated_latency_ms": 2100
}
```

**Reason Values:**
- `explicit_preference` — User specified core
- `archetype_routing_rule` — Config-based routing
- `fallback_healthy` — First healthy core
- `fallback_first` — First available core

---

### 🤖 Agent Management (`/agents`)

#### GET /agents
List all agents.

```bash
curl http://localhost:8000/api/v1/agents
```

**Response (200 OK):**
```json
{
  "agents": [
    {
      "name": "senior",
      "archetype": "senior",
      "description": "Senior developer LLM - complex analysis",
      "assigned_cores": ["ollama_big"],
      "metrics": {
        "tasks_executed": 42,
        "success_rate": 98.5,
        "avg_task_time_ms": 2500,
        "total_tokens_processed": 15234
      }
    }
  ],
  "total": 4
}
```

**Available Agents:**
- `senior` — Complex analysis, architecture
- `junior` — Code generation, simple tasks
- `sentinel` — Monitoring, security
- `gitAgent` — Repository analysis

---

#### GET /agents/{agent_name}
Get specific agent details.

```bash
curl http://localhost:8000/api/v1/agents/senior
```

---

### 🖥️ System Management (`/system`)

#### GET /
Root endpoint (API info).

```bash
curl http://localhost:8000/
```

**Response (200 OK):**
```json
{
  "name": "Yberion OS API",
  "version": "1.0.0-beta",
  "description": "REST API for real-time LLM task orchestration",
  "docs": "/docs",
  "openapi": "/openapi.json"
}
```

---

#### GET /health
Quick health check.

```bash
curl http://localhost:8000/health
```

**Response (200 OK):**
```json
{
  "status": "healthy",
  "timestamp": "2025-12-06T10:31:00Z",
  "cores_available": 3
}
```

---

#### GET /api/v1/system/health
Detailed system health.

```bash
curl http://localhost:8000/api/v1/system/health
```

**Response (200 OK):**
```json
{
  "status": "healthy",
  "timestamp": "2025-12-06T10:31:00Z",
  "components": {
    "kernel": "healthy",
    "task_queue": "healthy",
    "llm_backends": "healthy",
    "api_server": "healthy"
  },
  "cores_healthy": 3,
  "cores_total": 3,
  "active_tasks": 2,
  "queued_tasks": 5
}
```

---

#### GET /api/v1/system/info
System information.

```bash
curl http://localhost:8000/api/v1/system/info
```

**Response (200 OK):**
```json
{
  "version": "1.0.0-beta",
  "api_version": "v1",
  "yberion_os_version": "Phase-1.1",
  "python_version": "3.11.7",
  "uptime_seconds": 3600,
  "hostname": "yberion-desktop",
  "config": {
    "max_concurrent_tasks": 10,
    "default_timeout_seconds": 300,
    "log_level": "INFO"
  }
}
```

---

#### GET /api/v1/system/stats
System statistics.

```bash
curl http://localhost:8000/api/v1/system/stats
```

**Response (200 OK):**
```json
{
  "session_stats": {
    "uptime_seconds": 3600,
    "total_tasks_submitted": 247,
    "total_tasks_completed": 242,
    "total_tasks_failed": 2,
    "total_tasks_cancelled": 3,
    "total_tokens_processed": 123456,
    "average_task_latency_ms": 2150
  },
  "throughput": {
    "tasks_per_minute": 4.1,
    "tokens_per_second": 34.3,
    "avg_tokens_per_task": 500
  }
}
```

---

## Error Handling

### HTTP Status Codes

| Code | Meaning | Example |
|------|---------|---------|
| 200 | OK | GET successful |
| 202 | Accepted | Task submitted |
| 400 | Bad Request | Invalid parameter |
| 404 | Not Found | Task doesn't exist |
| 422 | Validation Error | Invalid input data |
| 500 | Server Error | Kernel error |
| 503 | Service Unavailable | Cores offline |

### Error Response Format

All errors follow consistent format:

```json
{
  "error": "task_not_found",
  "detail": "Task with ID 'task_xyz' not found",
  "status_code": 404,
  "timestamp": "2025-12-06T10:31:00Z",
  "request_id": "req_abc123"
}
```

---

## Examples

### Example 1: Submit and Monitor a Task

```bash
# 1. Submit task
RESPONSE=$(curl -s -X POST http://localhost:8000/api/v1/tasks/submit \
  -H "Content-Type: application/json" \
  -d '{
    "name": "code_review",
    "archetype": "senior",
    "payload": {"code": "def test(): pass"},
    "priority": 8
  }')

TASK_ID=$(echo $RESPONSE | grep -o '"task_id":"[^"]*' | cut -d'"' -f4)
echo "Task submitted: $TASK_ID"

# 2. Poll for completion
while true; do
  STATUS=$(curl -s http://localhost:8000/api/v1/tasks/$TASK_ID | grep -o '"status":"[^"]*')
  echo "Status: $STATUS"
  
  if [[ $STATUS == *"completed"* ]] || [[ $STATUS == *"failed"* ]]; then
    break
  fi
  
  sleep 2
done

# 3. Get result
curl http://localhost:8000/api/v1/tasks/$TASK_ID/result
```

---

### Example 2: Route Analysis

```bash
# Test routing for senior archetype
curl -X POST http://localhost:8000/api/v1/routing/test \
  -H "Content-Type: application/json" \
  -d '{"archetype": "senior"}'

# Check which core would be used
# Output: {"selected_core": "ollama_big", "reason": "archetype_routing_rule", ...}
```

---

### Example 3: System Dashboard

```bash
# Get everything you need for a dashboard
curl http://localhost:8000/api/v1/system/health
curl http://localhost:8000/api/v1/cores/metrics/aggregated
curl http://localhost:8000/api/v1/tasks?status=executing
curl http://localhost:8000/api/v1/system/stats
```

---

## WebSocket Support (Phase 1b.2)

**Planned feature for live task streaming.**

```
ws://localhost:8000/api/v1/tasks/{task_id}/stream
```

Will provide real-time updates as task executes.

---

## Rate Limiting (Phase 1b+)

**Planned for security hardening.**

Endpoints will be rate-limited per API key:
- Free tier: 100 requests/minute
- Premium tier: 1000 requests/minute

---

## Testing the API

### Using curl

```bash
# Health check
curl http://localhost:8000/health

# List tasks
curl http://localhost:8000/api/v1/tasks

# Submit task
curl -X POST http://localhost:8000/api/v1/tasks/submit \
  -H "Content-Type: application/json" \
  -d '{"name":"test","archetype":"senior","payload":{"x":1}}'
```

### Using Python

```python
import requests

# Submit task
response = requests.post(
    'http://localhost:8000/api/v1/tasks/submit',
    json={
        'name': 'analyze',
        'archetype': 'senior',
        'payload': {'input': 'code here'}
    }
)
task_id = response.json()['task_id']

# Check status
response = requests.get(f'http://localhost:8000/api/v1/tasks/{task_id}')
print(response.json())
```

### Using Postman

1. Import OpenAPI schema: `http://localhost:8000/openapi.json`
2. Or import `POSTMAN_COLLECTION.json` (see documentation)

---

## Next Steps

- **Phase 1b.1:** Current (Core endpoints)
- **Phase 1b.2:** WebSocket streaming for live updates
- **Phase 1b.3:** Authentication & rate limiting
- **Phase 1c:** Rich dashboard with real-time analytics

---

## Support

- **API Docs:** http://localhost:8000/docs (interactive)
- **ReDoc:** http://localhost:8000/redoc (static reference)
- **Issues:** Check TROUBLESHOOTING.md

