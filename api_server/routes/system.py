"""
System management routes.

Endpoints for system health, info, and statistics.
"""

import logging
from fastapi import APIRouter, HTTPException
from datetime import datetime
import platform
import time

from ..models import (
    SystemHealthResponse, SystemInfoResponse, SystemStatsResponse,
    SessionStats, Throughput
)

logger = logging.getLogger(__name__)
router = APIRouter()

_startup_time = time.time()
_session_stats = {
    "total_tasks_submitted": 0,
    "total_tasks_completed": 0,
    "total_tasks_failed": 0,
    "total_tasks_cancelled": 0,
    "total_tokens_processed": 0,
}


def _get_kernel():
    """Get kernel instance."""
    from ..main import _kernel_instance
    if _kernel_instance is None:
        raise HTTPException(status_code=503, detail="Kernel not initialized")
    return _kernel_instance


@router.get("/health", response_model=SystemHealthResponse)
async def system_health():
    """Get overall system health."""
    try:
        kernel = _get_kernel()
        cores_dict = kernel.llm_cores if hasattr(kernel, 'llm_cores') else {}
        
        # Check components
        components = {
            "kernel": "healthy",
            "task_queue": "healthy",
            "llm_backends": "healthy",
            "api_server": "healthy"
        }
        
        # Count healthy cores
        cores_healthy = 0
        for core_instance in cores_dict.values():
            try:
                if hasattr(core_instance, 'health_check'):
                    health = core_instance.health_check()
                    if health.get('status') == 'healthy' or health.get('healthy', False):
                        cores_healthy += 1
            except:
                pass
        
        # Determine overall status
        if cores_healthy < len(cores_dict) / 2:
            components["llm_backends"] = "degraded"
            status = "degraded"
        else:
            status = "healthy"
        
        # Count active and queued tasks
        from .tasks import _tasks_store
        active_tasks = sum(1 for t in _tasks_store.values() if t["status"] == "executing")
        queued_tasks = sum(1 for t in _tasks_store.values() if t["status"] == "queued")
        
        return SystemHealthResponse(
            status=status,
            timestamp=datetime.utcnow(),
            components=components,
            cores_healthy=cores_healthy,
            cores_total=len(cores_dict),
            active_tasks=active_tasks,
            queued_tasks=queued_tasks
        )
        
    except Exception as e:
        logger.error(f"Error checking system health: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/info", response_model=SystemInfoResponse)
async def system_info():
    """Get system information and configuration."""
    try:
        uptime = int(time.time() - _startup_time)
        
        return SystemInfoResponse(
            version="1.0.0-beta",
            api_version="v1",
            yberion_os_version="Phase-1.1",
            python_version=platform.python_version(),
            uptime_seconds=uptime,
            hostname=platform.node(),
            config={
                "max_concurrent_tasks": 10,
                "default_timeout_seconds": 300,
                "log_level": "INFO",
                "api_host": "0.0.0.0",
                "api_port": 8000
            }
        )
        
    except Exception as e:
        logger.error(f"Error getting system info: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stats", response_model=SystemStatsResponse)
async def system_stats():
    """Get aggregated system statistics."""
    try:
        uptime = int(time.time() - _startup_time)
        
        # Get task counts
        from .tasks import _tasks_store
        total_submitted = len(_tasks_store)
        completed = sum(1 for t in _tasks_store.values() if t["status"] == "completed")
        failed = sum(1 for t in _tasks_store.values() if t["status"] == "failed")
        cancelled = sum(1 for t in _tasks_store.values() if t["status"] == "cancelled")
        
        # Calculate tokens and latencies
        total_tokens = 0
        latencies = []
        for task in _tasks_store.values():
            total_tokens += task["metrics"].get("tokens_used", 0)
            if task["metrics"].get("latency_ms", 0) > 0:
                latencies.append(task["metrics"]["latency_ms"])
        
        avg_latency = sum(latencies) / len(latencies) if latencies else 0.0
        
        # Calculate throughput
        tasks_per_minute = (total_submitted / uptime * 60) if uptime > 0 else 0.0
        tokens_per_second = (total_tokens / uptime) if uptime > 0 else 0.0
        avg_tokens_per_task = (total_tokens / total_submitted) if total_submitted > 0 else 0.0
        
        session_stats = SessionStats(
            uptime_seconds=uptime,
            total_tasks_submitted=total_submitted,
            total_tasks_completed=completed,
            total_tasks_failed=failed,
            total_tasks_cancelled=cancelled,
            total_tokens_processed=total_tokens,
            average_task_latency_ms=avg_latency
        )
        
        throughput = Throughput(
            tasks_per_minute=round(tasks_per_minute, 2),
            tokens_per_second=round(tokens_per_second, 2),
            avg_tokens_per_task=round(avg_tokens_per_task, 2)
        )
        
        return SystemStatsResponse(
            session_stats=session_stats,
            throughput=throughput
        )
        
    except Exception as e:
        logger.error(f"Error getting system stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))
