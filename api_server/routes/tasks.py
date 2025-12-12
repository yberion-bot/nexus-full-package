"""
Task management routes.

Endpoints for submitting, querying, and managing tasks.
"""

import logging
from fastapi import APIRouter, HTTPException, Query, Depends
from typing import Optional, List
from datetime import datetime
import uuid

from ..models import (
    TaskSubmitRequest, TaskResponse, TaskResultResponse, 
    TaskListResponse, TaskMetrics, TaskStatus
)

logger = logging.getLogger(__name__)
router = APIRouter()

# In-memory task store (Phase 1b.1) - later: persistent storage
_tasks_store = {}
_task_counter = 0


def _generate_task_id():
    """Generate unique task ID."""
    return f"task_{uuid.uuid4().hex[:12]}"


def _get_kernel():
    """Get kernel instance from app context."""
    from ..main import _kernel_instance
    if _kernel_instance is None:
        raise HTTPException(status_code=503, detail="Kernel not initialized")
    return _kernel_instance


@router.post("/submit", response_model=TaskResponse, status_code=202)
async def submit_task(request: TaskSubmitRequest):
    """
    Submit a new task for execution.
    
    Returns 202 Accepted with task ID. Task executes asynchronously.
    """
    try:
        kernel = _get_kernel()
        task_id = _generate_task_id()
        
        # Create task object
        task = {
            "task_id": task_id,
            "name": request.name,
            "archetype": request.archetype,
            "status": TaskStatus.QUEUED,
            "progress": 0,
            "payload": request.payload,
            "priority": request.priority,
            "timeout": request.timeout,
            "llm_core": request.llm_core,
            "created_at": datetime.utcnow(),
            "started_at": None,
            "completed_at": None,
            "metrics": {"tokens_used": 0, "latency_ms": 0},
            "result": None,
            "error": None
        }
        
        # Store task
        _tasks_store[task_id] = task
        logger.info(f"Task submitted: {task_id} ({request.name})")
        
        # Queue task in kernel
        try:
            kernel.submit_task(
                task_name=request.name,
                task_archetype=request.archetype,
                task_payload=request.payload,
                task_priority=request.priority,
                task_timeout=request.timeout
            )
        except Exception as e:
            logger.warning(f"Task queued in API but kernel submission failed: {e}")
            # API still accepts it - kernel will handle async
        
        return TaskResponse(
            task_id=task_id,
            name=request.name,
            status=TaskStatus.QUEUED,
            progress=0,
            archetype=request.archetype,
            llm_core=request.llm_core,
            created_at=task["created_at"],
            metrics=TaskMetrics(**task["metrics"])
        )
        
    except Exception as e:
        logger.error(f"Error submitting task: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{task_id}", response_model=TaskResponse)
async def get_task_status(task_id: str):
    """Get status of a specific task."""
    if task_id not in _tasks_store:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
    
    task = _tasks_store[task_id]
    return TaskResponse(
        task_id=task["task_id"],
        name=task["name"],
        status=task["status"],
        progress=task["progress"],
        archetype=task["archetype"],
        llm_core=task["llm_core"],
        created_at=task["created_at"],
        started_at=task["started_at"],
        completed_at=task["completed_at"],
        metrics=TaskMetrics(**task["metrics"])
    )


@router.get("/{task_id}/result", response_model=TaskResultResponse)
async def get_task_result(task_id: str):
    """Get result of a completed task."""
    if task_id not in _tasks_store:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
    
    task = _tasks_store[task_id]
    
    if task["status"] not in [TaskStatus.COMPLETED, TaskStatus.FAILED]:
        raise HTTPException(
            status_code=400,
            detail=f"Task {task_id} not completed (status: {task['status']})"
        )
    
    completion_time = 0
    if task["started_at"] and task["completed_at"]:
        delta = task["completed_at"] - task["started_at"]
        completion_time = int(delta.total_seconds() * 1000)
    
    return TaskResultResponse(
        task_id=task_id,
        status=task["status"],
        result=task["result"],
        error=task["error"],
        execution_time_ms=completion_time,
        tokens_used=task["metrics"]["tokens_used"],
        model_used=task["metrics"].get("model_used"),
        completed_at=task["completed_at"] or datetime.utcnow()
    )


@router.get("", response_model=TaskListResponse)
async def list_tasks(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    status: Optional[str] = Query(None),
    archetype: Optional[str] = Query(None),
    created_after: Optional[str] = Query(None)
):
    """
    List tasks with optional filtering.
    
    Query parameters:
    - skip: Number of tasks to skip
    - limit: Maximum tasks to return (max 100)
    - status: Filter by task status
    - archetype: Filter by archetype
    - created_after: ISO datetime string
    """
    # Filter tasks
    filtered = list(_tasks_store.values())
    
    if status:
        try:
            status_enum = TaskStatus(status)
            filtered = [t for t in filtered if t["status"] == status_enum]
        except ValueError:
            raise HTTPException(status_code=400, detail=f"Invalid status: {status}")
    
    if archetype:
        filtered = [t for t in filtered if t["archetype"] == archetype]
    
    if created_after:
        try:
            after_dt = datetime.fromisoformat(created_after.replace("Z", "+00:00"))
            filtered = [t for t in filtered if t["created_at"] > after_dt]
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid datetime format")
    
    # Sort by created_at descending
    filtered.sort(key=lambda x: x["created_at"], reverse=True)
    
    # Paginate
    total = len(filtered)
    tasks = filtered[skip : skip + limit]
    
    return TaskListResponse(
        tasks=[
            TaskResponse(
                task_id=t["task_id"],
                name=t["name"],
                status=t["status"],
                progress=t["progress"],
                archetype=t["archetype"],
                llm_core=t["llm_core"],
                created_at=t["created_at"],
                started_at=t["started_at"],
                completed_at=t["completed_at"],
                metrics=TaskMetrics(**t["metrics"])
            )
            for t in tasks
        ],
        total=total,
        skip=skip,
        limit=limit
    )


@router.post("/{task_id}/cancel", response_model=TaskResponse)
async def cancel_task(task_id: str):
    """Cancel a task that's queued or executing."""
    if task_id not in _tasks_store:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
    
    task = _tasks_store[task_id]
    
    if task["status"] in [TaskStatus.COMPLETED, TaskStatus.FAILED, TaskStatus.CANCELLED]:
        raise HTTPException(
            status_code=400,
            detail=f"Cannot cancel task with status {task['status']}"
        )
    
    task["status"] = TaskStatus.CANCELLED
    task["completed_at"] = datetime.utcnow()
    logger.info(f"Task cancelled: {task_id}")
    
    return TaskResponse(
        task_id=task["task_id"],
        name=task["name"],
        status=task["status"],
        progress=task["progress"],
        archetype=task["archetype"],
        llm_core=task["llm_core"],
        created_at=task["created_at"],
        started_at=task["started_at"],
        completed_at=task["completed_at"],
        metrics=TaskMetrics(**task["metrics"])
    )
