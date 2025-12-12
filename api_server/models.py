"""
Pydantic request/response models for API validation.
"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, List, Any
from datetime import datetime
from enum import Enum


class TaskStatus(str, Enum):
    """Task lifecycle states."""
    QUEUED = "queued"
    EXECUTING = "executing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class CoreStatus(str, Enum):
    """LLM core health states."""
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    OFFLINE = "offline"


# ============================================================================
# TASK MODELS
# ============================================================================

class TaskSubmitRequest(BaseModel):
    """Request to submit a new task."""
    name: str = Field(..., description="Task name/identifier")
    archetype: str = Field(
        ..., 
        description="LLM archetype (senior, junior, sentinel, gitAgent)"
    )
    payload: Dict[str, Any] = Field(..., description="Task input data")
    priority: int = Field(5, ge=1, le=10, description="Priority level (1-10)")
    timeout: int = Field(300, ge=10, le=3600, description="Timeout in seconds")
    llm_core: Optional[str] = Field(None, description="Optional explicit core")


class TaskMetrics(BaseModel):
    """Metrics for a task execution."""
    tokens_used: int = 0
    latency_ms: int = 0
    model_used: Optional[str] = None


class TaskResponse(BaseModel):
    """Response containing task metadata."""
    task_id: str
    name: str
    status: TaskStatus
    progress: int = Field(0, ge=0, le=100)
    archetype: str
    llm_core: Optional[str] = None
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    metrics: TaskMetrics = Field(default_factory=TaskMetrics)


class TaskResultResponse(BaseModel):
    """Response containing task result."""
    task_id: str
    status: TaskStatus
    result: Optional[str] = None
    error: Optional[str] = None
    execution_time_ms: int = 0
    tokens_used: int = 0
    model_used: Optional[str] = None
    completed_at: datetime


class TaskListResponse(BaseModel):
    """Response containing list of tasks."""
    tasks: List[TaskResponse]
    total: int
    skip: int
    limit: int


# ============================================================================
# CORE MODELS
# ============================================================================

class CoreMetrics(BaseModel):
    """Metrics for an LLM core."""
    tasks_executed: int = 0
    tasks_failed: int = 0
    success_rate: float = 100.0
    total_tokens_processed: int = 0
    avg_latency_ms: float = 0.0
    uptime_seconds: int = 0


class CoreResponse(BaseModel):
    """Response containing core information."""
    core_id: str
    type: str
    model: str
    status: CoreStatus
    api_url: Optional[str] = None
    metrics: CoreMetrics = Field(default_factory=CoreMetrics)


class CoreListResponse(BaseModel):
    """Response containing list of cores."""
    cores: List[CoreResponse]
    total: int


class HealthCheckResponse(BaseModel):
    """Response from health check."""
    healthy: bool
    timestamp: datetime
    response_time_ms: int = 0
    errors: List[str] = Field(default_factory=list)


class AllCoresHealthResponse(BaseModel):
    """Response from health check all."""
    all_healthy: bool
    cores_healthy: int
    cores_total: int
    timestamp: datetime
    checks: List[Dict[str, Any]]


class AggregatedMetricsResponse(BaseModel):
    """Aggregated metrics across all cores."""
    total_tasks: int = 0
    total_successes: int = 0
    total_failures: int = 0
    success_rate: float = 100.0
    total_tokens_processed: int = 0
    avg_latency_ms: float = 0.0
    uptime_seconds: int = 0
    cores_healthy: int = 0
    cores_total: int = 0


# ============================================================================
# ROUTING MODELS
# ============================================================================

class RoutingRulesRequest(BaseModel):
    """Request to update routing rules."""
    rules: Dict[str, str] = Field(..., description="Archetype to core mapping")


class RoutingRulesResponse(BaseModel):
    """Response containing routing rules."""
    rules: Dict[str, str]
    fallback_strategy: str = "healthy_first"


class RoutingTestRequest(BaseModel):
    """Request to test routing decision."""
    archetype: str
    core_preference: Optional[str] = None


class RoutingTestResponse(BaseModel):
    """Response from routing test."""
    selected_core: str
    reason: str  # archetype_routing_rule, explicit_preference, fallback
    core_healthy: bool
    estimated_latency_ms: float


# ============================================================================
# AGENT MODELS
# ============================================================================

class AgentMetrics(BaseModel):
    """Metrics for an agent."""
    tasks_executed: int = 0
    success_rate: float = 100.0
    avg_task_time_ms: float = 0.0
    total_tokens_processed: int = 0


class AgentResponse(BaseModel):
    """Response containing agent information."""
    name: str
    archetype: str
    description: str
    assigned_cores: List[str]
    metrics: AgentMetrics = Field(default_factory=AgentMetrics)


class AgentListResponse(BaseModel):
    """Response containing list of agents."""
    agents: List[AgentResponse]
    total: int


# ============================================================================
# SYSTEM MODELS
# ============================================================================

class SystemComponent(BaseModel):
    """Status of a system component."""
    name: str
    status: str  # healthy, degraded, offline


class SystemHealthResponse(BaseModel):
    """Response from system health check."""
    status: str
    timestamp: datetime
    components: Dict[str, str]
    cores_healthy: int
    cores_total: int
    active_tasks: int
    queued_tasks: int


class SystemInfoResponse(BaseModel):
    """Response containing system information."""
    version: str = "1.0.0-beta"
    api_version: str = "v1"
    yberion_os_version: str = "Phase-1.1"
    python_version: str
    uptime_seconds: int
    hostname: str
    config: Dict[str, Any]


class SessionStats(BaseModel):
    """Session statistics."""
    uptime_seconds: int = 0
    total_tasks_submitted: int = 0
    total_tasks_completed: int = 0
    total_tasks_failed: int = 0
    total_tasks_cancelled: int = 0
    total_tokens_processed: int = 0
    average_task_latency_ms: float = 0.0


class Throughput(BaseModel):
    """Throughput metrics."""
    tasks_per_minute: float = 0.0
    tokens_per_second: float = 0.0
    avg_tokens_per_task: float = 0.0


class SystemStatsResponse(BaseModel):
    """Response containing system statistics."""
    session_stats: SessionStats = Field(default_factory=SessionStats)
    throughput: Throughput = Field(default_factory=Throughput)


# ============================================================================
# ERROR MODELS
# ============================================================================

class ErrorResponse(BaseModel):
    """Standard error response."""
    error: str
    detail: str
    status_code: int
    timestamp: datetime
    request_id: Optional[str] = None


# ============================================================================
# WEBSOCKET MODELS
# ============================================================================

class WSProgressMessage(BaseModel):
    """WebSocket progress update message."""
    type: str = "progress"
    progress: int
    tokens_generated: int
    timestamp: datetime


class WSStatusChangeMessage(BaseModel):
    """WebSocket status change message."""
    type: str = "status_change"
    status: TaskStatus
    result: Optional[str] = None
    error: Optional[str] = None
    timestamp: datetime


class WSErrorMessage(BaseModel):
    """WebSocket error message."""
    type: str = "error"
    error: str
    timestamp: datetime
