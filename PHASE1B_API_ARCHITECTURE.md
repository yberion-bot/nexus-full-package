# Phase 1b: REST API Architecture & Design

**Status:** Planning & Design  
**Start Date:** December 6, 2025  
**Target Duration:** 4-5 weeks  
**Milestone:** Expose Yberion OS externally with FastAPI  

---

## 1. Overview

Phase 1b builds upon Phase 1.1's real LLM execution by exposing the Yberion OS through a production-grade REST API. This enables:

- **External task submission** from any HTTP client
- **Multi-client orchestration** (web UI, CLI, other services)
- **Real-time updates** via WebSocket
- **Full system introspection** (cores, agents, metrics, routing)
- **Task lifecycle management** (submit, status, cancel, results)

---

## 2. Architecture

### 2.1 System Components

```
┌─────────────────────────────────────────────────────────────┐
│                      External Clients                       │
│  (Web UI, CLI, Mobile App, 3rd-party Services)              │
└──────────────────────┬──────────────────────────────────────┘
                       │ HTTP/WebSocket
                       ▼
┌─────────────────────────────────────────────────────────────┐
│                    FastAPI Server                           │
│                                                              │
│  ┌──────────────┬──────────────┬──────────────┐             │
│  │ Task API     │ Core API     │ Agent API    │             │
│  ├──────────────┼──────────────┼──────────────┤             │
│  │ /task        │ /cores       │ /agents      │             │
│  │ /status      │ /routing     │ /performance │             │
│  │ /ws          │ /health      │ /config      │             │
│  └──────────────┴──────────────┴──────────────┘             │
│                       ▲                                      │
│                       │                                      │
└───────────────────────┼──────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│                 Yberion OS Core (Phase 1.1)                 │
│                                                              │
│  ┌──────────────┬──────────────┬──────────────┐             │
│  │ UCK Kernel   │ Task Queue   │ LLM Manager  │             │
│  ├──────────────┼──────────────┼──────────────┤             │
│  │ Boot Orch.   │ Workers      │ Ollama Core  │             │
│  │ Persistence  │ Progress Br. │ Config Mgr.  │             │
│  └──────────────┴──────────────┴──────────────┘             │
│                                                              │
│  ┌──────────────────────────────────────────────┐           │
│  │           LLM Backends (Real Inference)       │           │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐   │           │
│  │  │ Ollama   │  │ OpenAI   │  │ Claude   │   │           │
│  │  │ (Local)  │  │ (Future) │  │ (Future) │   │           │
│  │  └──────────┘  └──────────┘  └──────────┘   │           │
│  └──────────────────────────────────────────────┘           │
└─────────────────────────────────────────────────────────────┘
```

### 2.2 API Layers

**Layer 1: Task Management**
- Submit new tasks
- Query task status
- Retrieve task results
- Cancel tasks
- Stream task progress

**Layer 2: Core Management**
- List available LLM cores
- Health check cores
- View core metrics
- Configure routing rules
- Get aggregated metrics

**Layer 3: Agent Management**
- List agents (senior, junior, sentinel, gitAgent, etc.)
- Query agent performance
- View agent routing
- Agent-specific metrics
- Agent configuration

**Layer 4: System Management**
- Server health
- System configuration
- Version information
- Diagnostic endpoints

---

## 3. API Endpoints

### 3.1 Task Management (`/api/v1/tasks`)

#### POST `/api/v1/tasks/submit`
Submit a new task for execution
```
Request:
{
  "name": "analyze_code",
  "archetype": "senior",
  "payload": {
    "input": "def hello(): pass",
    "llm_core": "ollama_big"  // optional, explicit core
  },
  "priority": 5,  // 1-10, default 5
  "timeout": 300   // seconds
}

Response (202 Accepted):
{
  "task_id": "task_abc123xyz",
  "status": "queued",
  "created_at": "2025-12-06T10:30:45Z",
  "estimated_completion": "2025-12-06T10:31:15Z"
}
```

#### GET `/api/v1/tasks/{task_id}`
Get task status and metadata
```
Response (200 OK):
{
  "task_id": "task_abc123xyz",
  "name": "analyze_code",
  "status": "executing",
  "progress": 65,
  "archetype": "senior",
  "llm_core": "ollama_big",
  "created_at": "2025-12-06T10:30:45Z",
  "started_at": "2025-12-06T10:30:50Z",
  "estimated_completion": "2025-12-06T10:31:15Z",
  "metrics": {
    "tokens_used": 245,
    "latency_ms": 2340
  }
}
```

#### GET `/api/v1/tasks/{task_id}/result`
Get task output/result
```
Response (200 OK):
{
  "task_id": "task_abc123xyz",
  "result": "The code defines a function...",
  "status": "completed",
  "execution_time_ms": 5230,
  "tokens_used": 512,
  "model_used": "llama2",
  "completed_at": "2025-12-06T10:31:12Z"
}
```

#### GET `/api/v1/tasks`
List all tasks (with pagination)
```
Query Params:
  ?skip=0&limit=50
  ?status=executing
  ?archetype=senior
  ?created_after=2025-12-06T00:00:00Z

Response (200 OK):
{
  "tasks": [
    { task object },
    { task object }
  ],
  "total": 247,
  "skip": 0,
  "limit": 50
}
```

#### POST `/api/v1/tasks/{task_id}/cancel`
Cancel an in-flight task
```
Response (200 OK):
{
  "task_id": "task_abc123xyz",
  "status": "cancelled",
  "cancelled_at": "2025-12-06T10:31:15Z"
}
```

#### WebSocket `/api/v1/tasks/{task_id}/stream`
Live task progress (tokens, status updates)
```
Connection: ws://localhost:8000/api/v1/tasks/task_abc123xyz/stream

Messages (server → client):
{
  "type": "progress",
  "progress": 35,
  "tokens_generated": 127,
  "timestamp": "2025-12-06T10:31:00Z"
}

{
  "type": "status_change",
  "status": "completed",
  "result": "Full result text here...",
  "timestamp": "2025-12-06T10:31:15Z"
}
```

---

### 3.2 Core Management (`/api/v1/cores`)

#### GET `/api/v1/cores`
List all LLM cores
```
Response (200 OK):
{
  "cores": [
    {
      "core_id": "ollama_big",
      "type": "ollama",
      "model": "llama2",
      "status": "healthy",
      "tasks_executed": 42,
      "success_rate": 98.5,
      "tokens_processed": 15234,
      "avg_latency_ms": 2100
    },
    {
      "core_id": "ollama_small",
      "type": "ollama",
      "model": "neural-chat",
      "status": "healthy",
      "tasks_executed": 89,
      "success_rate": 99.2,
      "tokens_processed": 8392,
      "avg_latency_ms": 1200
    }
  ]
}
```

#### GET `/api/v1/cores/{core_id}`
Get specific core details
```
Response (200 OK):
{
  "core_id": "ollama_big",
  "type": "ollama",
  "model": "llama2",
  "api_url": "http://localhost:11434",
  "status": "healthy",
  "last_health_check": "2025-12-06T10:31:00Z",
  "metrics": {
    "tasks_executed": 42,
    "tasks_failed": 1,
    "success_rate": 97.6,
    "total_tokens": 15234,
    "avg_latency_ms": 2100,
    "uptime_seconds": 3600
  }
}
```

#### GET `/api/v1/cores/{core_id}/health`
Health check specific core
```
Response (200 OK):
{
  "core_id": "ollama_big",
  "healthy": true,
  "model_available": true,
  "response_time_ms": 45,
  "timestamp": "2025-12-06T10:31:00Z"
}
```

#### GET `/api/v1/cores/health/all`
Health check all cores
```
Response (200 OK):
{
  "all_healthy": true,
  "checks": [
    {
      "core_id": "ollama_big",
      "healthy": true,
      "response_time_ms": 45
    },
    {
      "core_id": "ollama_small",
      "healthy": true,
      "response_time_ms": 52
    }
  ],
  "timestamp": "2025-12-06T10:31:00Z"
}
```

#### GET `/api/v1/cores/metrics/aggregated`
Aggregated metrics across all cores
```
Response (200 OK):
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

### 3.3 Routing Management (`/api/v1/routing`)

#### GET `/api/v1/routing/rules`
Get current routing configuration
```
Response (200 OK):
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

#### PUT `/api/v1/routing/rules`
Update routing rules
```
Request:
{
  "rules": {
    "senior": "ollama_big",
    "junior": "ollama_mid",
    "sentinel": "ollama_big"
  }
}

Response (200 OK):
{
  "status": "updated",
  "rules": { updated rules }
}
```

#### POST `/api/v1/routing/test`
Test routing decision for hypothetical task
```
Request:
{
  "archetype": "senior",
  "core_preference": null
}

Response (200 OK):
{
  "selected_core": "ollama_big",
  "reason": "archetype_routing_rule",
  "core_healthy": true,
  "estimated_latency_ms": 2100
}
```

---

### 3.4 Agent Management (`/api/v1/agents`)

#### GET `/api/v1/agents`
List all agents
```
Response (200 OK):
{
  "agents": [
    {
      "name": "senior",
      "archetype": "senior",
      "description": "Senior developer LLM",
      "assigned_cores": ["ollama_big"],
      "tasks_executed": 42,
      "success_rate": 98.5,
      "performance_tier": "excellent"
    },
    {
      "name": "junior",
      "archetype": "junior",
      "description": "Junior developer LLM",
      "assigned_cores": ["ollama_small"],
      "tasks_executed": 89,
      "success_rate": 99.2,
      "performance_tier": "excellent"
    }
  ]
}
```

#### GET `/api/v1/agents/{agent_name}`
Get specific agent details
```
Response (200 OK):
{
  "name": "senior",
  "archetype": "senior",
  "description": "Senior developer LLM",
  "assigned_cores": ["ollama_big"],
  "metrics": {
    "tasks_executed": 42,
    "success_rate": 98.5,
    "avg_task_time_ms": 2500,
    "total_tokens_processed": 15234
  }
}
```

---

### 3.5 System Management (`/api/v1/system`)

#### GET `/api/v1/system/health`
Overall system health
```
Response (200 OK):
{
  "status": "healthy",
  "components": {
    "kernel": "healthy",
    "task_queue": "healthy",
    "llm_backends": "healthy",
    "api_server": "healthy"
  },
  "cores_healthy": 3,
  "cores_total": 3,
  "active_tasks": 2,
  "queued_tasks": 5,
  "timestamp": "2025-12-06T10:31:00Z"
}
```

#### GET `/api/v1/system/info`
System information and configuration
```
Response (200 OK):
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

#### GET `/api/v1/system/stats`
Aggregated system statistics
```
Response (200 OK):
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

## 4. Data Models

### 4.1 Request/Response Schemas

```python
# Pydantic models for request validation

class TaskSubmitRequest:
    name: str
    archetype: str
    payload: dict
    priority: int = 5  # 1-10
    timeout: int = 300
    llm_core: Optional[str] = None

class TaskResponse:
    task_id: str
    name: str
    status: str  # queued, executing, completed, failed, cancelled
    progress: int  # 0-100
    created_at: datetime
    started_at: Optional[datetime]
    completed_at: Optional[datetime]

class CoreResponse:
    core_id: str
    type: str
    model: str
    status: str
    metrics: dict

class HealthCheckResponse:
    healthy: bool
    timestamp: datetime
    checks: List[dict]

class ErrorResponse:
    error: str
    detail: str
    timestamp: datetime
    request_id: str
```

---

## 5. Error Handling

All endpoints follow standardized error responses:

```json
{
  "error": "task_not_found",
  "detail": "Task with ID 'task_abc' not found",
  "status_code": 404,
  "timestamp": "2025-12-06T10:31:00Z",
  "request_id": "req_12345"
}
```

### Status Codes
- **200 OK** — Successful GET, immediate completion
- **202 Accepted** — Task submitted, processing asynchronously
- **400 Bad Request** — Invalid request parameters
- **404 Not Found** — Resource not found
- **422 Unprocessable Entity** — Validation error
- **500 Internal Server Error** — Server error
- **503 Service Unavailable** — All cores down

---

## 6. Authentication & Security (Phase 1b+)

### Planned (not in initial v1.0)
- API key authentication
- Rate limiting per client
- Request signing
- CORS configuration
- HTTPS/TLS support
- Request audit logging

---

## 7. Implementation Plan

### Week 1-2: Core API
- [x] FastAPI setup and configuration
- [x] Pydantic models for validation
- [x] Task submission endpoint
- [x] Task status endpoint
- [x] Core list and health endpoints
- [x] Basic error handling

### Week 2: Advanced Features
- [ ] WebSocket streaming
- [ ] Routing management endpoints
- [ ] Agent management endpoints
- [ ] System stats endpoints
- [ ] Pagination and filtering

### Week 3: Testing & Documentation
- [ ] Comprehensive API tests (unit + integration)
- [ ] OpenAPI/Swagger documentation
- [ ] Postman collection
- [ ] Usage examples
- [ ] Performance testing

### Week 4-5: Polish & Deployment
- [ ] Error handling improvements
- [ ] Logging and monitoring
- [ ] Performance optimization
- [ ] Security review
- [ ] Docker configuration
- [ ] Deployment guide

---

## 8. Technology Stack

- **FastAPI** 0.104.1 — Web framework (already available)
- **Pydantic** 2.x — Data validation
- **Uvicorn** — ASGI server
- **python-socketio** — WebSocket support
- **APScheduler** — Task scheduling (if needed)

---

## 9. Configuration

API server will be configured via environment variables:

```
YBERION_API_HOST=0.0.0.0
YBERION_API_PORT=8000
YBERION_API_LOG_LEVEL=INFO
YBERION_API_WORKERS=4
YBERION_API_RELOAD=False
YBERION_API_CORS_ORIGINS=["http://localhost:3000", "http://localhost:5173"]
```

---

## 10. Success Metrics

- [ ] All endpoints respond with correct status codes
- [ ] Request validation catches invalid input
- [ ] Task execution flows through API correctly
- [ ] WebSocket maintains live connections
- [ ] API documentation is complete and accurate
- [ ] Performance: API adds <50ms overhead per request
- [ ] 100+ concurrent task submissions handled
- [ ] Rate limiting prevents abuse
- [ ] Error messages are helpful and consistent

---

## 11. Rollout Plan

**Phase 1b.1: Local API** (Week 1-2)
- Localhost only, no external access
- Basic endpoints working
- Full backward compatibility with GUI

**Phase 1b.2: External API** (Week 3-4)
- Network accessible (with firewall rules)
- WebSocket streaming live
- Full documentation ready

**Phase 1b.3: Production Ready** (Week 4-5)
- Security hardened
- Load testing validated
- Docker image ready
- Deployment guide complete

---

## 12. Next Milestones

After Phase 1b:
- **Phase 1c: Rich Dashboard** — Real-time analytics UI (5-7 weeks)
- **Phase 1d: Packaging** — Executables and deployment (7-8 weeks)

---

## Document Versions

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0 | Dec 6, 2025 | AI | Initial architecture design |

