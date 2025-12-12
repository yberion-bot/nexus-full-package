"""
UCK Kernel Core Module
======================
Unified Context Kernel: Core orchestrator for the Yberion OS.

- Task scheduling & execution
- Context/memory management
- Metrics collection
- REST API for external access
"""

import asyncio
import json
import logging
import threading
import time
import uuid
import queue
from dataclasses import dataclass, field, asdict
from typing import Dict, List, Any, Callable, Optional
from enum import Enum
from datetime import datetime
from pathlib import Path
from llm_backends.manager import LLMCoreManager
from llm_backends.config import LLMConfig

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] UCK [%(levelname)s]: %(message)s',
        handlers=[
            logging.FileHandler('uck_kernel.log', encoding='utf-8'),
            logging.StreamHandler()
        ]
    )
logger = logging.getLogger(__name__)


class TaskStatus(Enum):
    """Task lifecycle states."""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class Task:
    """Atomic unit of work in UCK."""
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    name: str = ""
    archetype: str = ""  # e.g., "Senior", "Junior", "Sentinel"
    status: TaskStatus = TaskStatus.PENDING
    created_at: float = field(default_factory=time.time)
    started_at: Optional[float] = None
    completed_at: Optional[float] = None
    payload: Dict[str, Any] = field(default_factory=dict)
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Serialize to dict."""
        data = asdict(self)
        data['status'] = self.status.value
        return data


@dataclass
class Metrics:
    """System metrics snapshot."""
    timestamp: float = field(default_factory=time.time)
    tasks_total: int = 0
    tasks_running: int = 0
    tasks_completed: int = 0
    tasks_failed: int = 0
    cpu_percent: float = 0.0
    memory_mb: float = 0.0
    active_agents: List[str] = field(default_factory=list)


class ContextManager:
    """Manages session-based context & state."""
    
    def __init__(self, max_size_mb: int = 512):
        self.max_size_mb = max_size_mb
        self.state: Dict[str, Any] = {}
        self.lock = threading.Lock()
        logger.info(f"ContextManager initialized (max {max_size_mb} MB)")
    
    def set(self, key: str, value: Any) -> None:
        """Store a value."""
        with self.lock:
            self.state[key] = value
    
    def get(self, key: str, default: Any = None) -> Any:
        """Retrieve a value."""
        with self.lock:
            return self.state.get(key, default)
    
    def delete(self, key: str) -> None:
        """Delete a key."""
        with self.lock:
            self.state.pop(key, None)
    
    def snapshot(self) -> Dict[str, Any]:
        """Get a snapshot of current state."""
        with self.lock:
            return dict(self.state)


class TaskQueue:
    """Thread-safe task queue & scheduler."""
    
    def __init__(self, num_workers: int = 4):
        self.queue: asyncio.Queue = None
        self.num_workers = num_workers
        self.tasks: Dict[str, Task] = {}
        self.lock = threading.Lock()
        self.workers = []
        logger.info(f"TaskQueue initialized with {num_workers} workers")
    
    def submit(self, task: Task) -> str:
        """Submit a task to the queue."""
        with self.lock:
            self.tasks[task.id] = task
        logger.info(f"Task submitted: {task.id} ({task.name})")
        return task.id
    
    def get_task(self, task_id: str) -> Optional[Task]:
        """Retrieve a task by ID."""
        with self.lock:
            return self.tasks.get(task_id)
    
    def list_tasks(self, status: Optional[TaskStatus] = None) -> List[Task]:
        """List all tasks, optionally filtered by status."""
        with self.lock:
            if status:
                return [t for t in self.tasks.values() if t.status == status]
            return list(self.tasks.values())
    
    def mark_running(self, task_id: str) -> None:
        """Mark task as running."""
        with self.lock:
            if task_id in self.tasks:
                self.tasks[task_id].status = TaskStatus.RUNNING
                self.tasks[task_id].started_at = time.time()
    
    def mark_completed(self, task_id: str, result: Dict[str, Any]) -> None:
        """Mark task as completed."""
        with self.lock:
            if task_id in self.tasks:
                self.tasks[task_id].status = TaskStatus.COMPLETED
                self.tasks[task_id].result = result
                self.tasks[task_id].completed_at = time.time()
    
    def mark_failed(self, task_id: str, error: str) -> None:
        """Mark task as failed."""
        with self.lock:
            if task_id in self.tasks:
                self.tasks[task_id].status = TaskStatus.FAILED
                self.tasks[task_id].error = error
                self.tasks[task_id].completed_at = time.time()


class MetricsCollector:
    """Collects & aggregates system metrics."""
    
    def __init__(self):
        self.history: List[Metrics] = []
        self.lock = threading.Lock()
        logger.info("MetricsCollector initialized")
    
    def record(self, metrics: Metrics) -> None:
        """Record a metrics snapshot."""
        with self.lock:
            self.history.append(metrics)
            # Keep last 1000 snapshots
            if len(self.history) > 1000:
                self.history.pop(0)
    
    def latest(self) -> Optional[Metrics]:
        """Get the latest metrics."""
        with self.lock:
            return self.history[-1] if self.history else None
    
    def aggregate(self, window_seconds: int = 60) -> Dict[str, Any]:
        """Aggregate metrics over a time window."""
        with self.lock:
            if not self.history:
                return {}
            
            now = time.time()
            recent = [m for m in self.history if now - m.timestamp <= window_seconds]
            
            if not recent:
                return {}
            
            return {
                "window_seconds": window_seconds,
                "count": len(recent),
                "avg_cpu": sum(m.cpu_percent for m in recent) / len(recent),
                "avg_memory_mb": sum(m.memory_mb for m in recent) / len(recent),
                "tasks_total": recent[-1].tasks_total,
                "tasks_running": recent[-1].tasks_running,
            }


class UCKernel:
    """
    Unified Context Kernel.
    
    Central orchestrator that manages:
    - Task scheduling & execution
    - Context & memory
    - Metrics collection
    - Agent lifecycle
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.context = ContextManager(max_size_mb=self.config.get("context_max_mb", 512))
        self.task_queue = TaskQueue(num_workers=self.config.get("num_workers", 4))
        self.metrics = MetricsCollector()
        self.agents: Dict[str, Dict[str, Any]] = {}  # agent_id -> agent_info
        
        # Initialize LLM Core Manager
        self.llm_manager = LLMCoreManager()
        self.llm_cores: Dict[str, Any] = {}  # Keep for backward compatibility
        
        self.shells: Dict[str, Any] = {}
        self._task_worker_thread: Optional[threading.Thread] = None
        self._task_worker_running = False
        self.is_running = False
        self.start_time = time.time()
        logger.info("UCKernel initialized with LLMCoreManager")
    
    def register_agent(self, agent_id: str, archetype: str, config: Dict[str, Any]) -> None:
        """Register an agent with UCK."""
        self.agents[agent_id] = {
            "id": agent_id,
            "archetype": archetype,
            "config": config,
            "registered_at": time.time(),
            "status": "idle"
        }
        logger.info(f"Agent registered: {agent_id} (archetype: {archetype})")

    def register_llm_core(self, name: str, core: Any) -> None:
        """Register an LLM core for task execution routing."""
        self.llm_cores[name] = core
        self.llm_manager.register_core(name, core)
        logger.info(f"LLM core registered: {name} (via manager)")

    def register_shell(self, name: str, shell: Any) -> None:
        """Register a shell adapter exposed to the kernel."""
        self.shells[name] = shell
        logger.info(f"Shell registered: {name}")
    
    def submit_task(self, name: str, archetype: str, payload: Dict[str, Any]) -> str:
        """Submit a task for execution."""
        task = Task(name=name, archetype=archetype, payload=payload)
        task_id = self.task_queue.submit(task)
        return task_id

    def _select_core_for_task(self, task: Task):
        """Intelligent core selection using LLMCoreManager."""
        try:
            # Try explicit core preference from task payload
            core_preference = None
            if isinstance(task.payload, dict):
                core_preference = task.payload.get('llm_core')
            
            # Let manager select core with fallback logic
            core = self.llm_manager.select_core_for_task(
                archetype=task.archetype,
                core_preference=core_preference
            )
            logger.debug(f"Task {task.id}: selected core via manager")
            return core
        
        except ValueError as e:
            # Fallback to any available core if manager fails
            logger.warning(f"Manager selection failed: {e}, using fallback")
            if self.llm_cores:
                return next(iter(self.llm_cores.values()))
            return None

    def _task_worker(self) -> None:
        """Background worker that executes pending tasks asynchronously."""
        logger.info("UCKernel: task worker started")
        while self._task_worker_running:
            try:
                tasks = self.task_queue.list_tasks()
                pending = [t for t in tasks if t.status == TaskStatus.PENDING]
                for task in pending:
                    # mark running and execute in a dedicated thread to avoid blocking loop
                    def run_task(t: Task):
                        try:
                            self.task_queue.mark_running(t.id)
                            core = self._select_core_for_task(t)
                            result = None
                            if core:
                                result = core.execute(t.payload.get('prompt', str(t.payload)), meta={'task_id': t.id})
                            else:
                                # fallback: echo
                                time.sleep(0.1)
                                result = {'core': 'none', 'result': f"echo:{t.payload}"}
                            self.task_queue.mark_completed(t.id, result)
                        except Exception as e:
                            self.task_queue.mark_failed(t.id, str(e))

                    th = threading.Thread(target=run_task, args=(task,), daemon=True)
                    th.start()
                # small sleep to avoid busy spin
                time.sleep(0.2)
            except Exception as e:
                logger.error(f"Error in task worker: {e}")
                time.sleep(1.0)
        logger.info("UCKernel: task worker stopped")
    
    def get_task_status(self, task_id: str) -> Optional[Dict[str, Any]]:
        """Get the status of a task."""
        task = self.task_queue.get_task(task_id)
        return task.to_dict() if task else None
    
    def list_tasks(self, status: Optional[str] = None) -> List[Dict[str, Any]]:
        """List all tasks."""
        task_status = None
        if status:
            task_status = TaskStatus(status)
        tasks = self.task_queue.list_tasks(status=task_status)
        return [t.to_dict() for t in tasks]
    
    def get_metrics(self) -> Dict[str, Any]:
        """Get current metrics snapshot."""
        latest = self.metrics.latest()
        if latest:
            return asdict(latest)
        return {}
    
    def get_metrics_aggregate(self, window_seconds: int = 60) -> Dict[str, Any]:
        """Get aggregated metrics over a window."""
        return self.metrics.aggregate(window_seconds)
    
    def get_status(self) -> Dict[str, Any]:
        """Get overall kernel status."""
        uptime = time.time() - self.start_time
        tasks = self.task_queue.list_tasks()
        return {
            "kernel_id": "uck-v1",
            "uptime_seconds": uptime,
            "is_running": self.is_running,
            "agents_registered": len(self.agents),
            "active_agents": list(self.agents.keys()),
            "tasks_total": len(tasks),
            "tasks_by_status": {
                "pending": len([t for t in tasks if t.status == TaskStatus.PENDING]),
                "running": len([t for t in tasks if t.status == TaskStatus.RUNNING]),
                "completed": len([t for t in tasks if t.status == TaskStatus.COMPLETED]),
                "failed": len([t for t in tasks if t.status == TaskStatus.FAILED]),
            }
        }

    def get_tasks_status(self) -> Dict[str, Dict[str, Any]]:
        """Get status of all tasks for GUI display."""
        tasks = self.task_queue.list_tasks()
        result = {}
        for task in tasks:
            elapsed = 0
            if task.started_at:
                elapsed = time.time() - task.started_at
            result[task.id] = {
                "id": task.id,
                "name": task.name,
                "status": task.status.value,
                "archetype": task.archetype,
                "created_at": task.created_at,
                "started_at": task.started_at,
                "completed_at": task.completed_at,
                "elapsed_seconds": elapsed,
                "progress": 100 if task.status == TaskStatus.COMPLETED else (50 if task.status == TaskStatus.RUNNING else 0),
                "result": task.result,
                "error": task.error
            }
        return result
    
    def start(self) -> None:
        """Start the kernel."""
        if self.is_running:
            logger.warning("Kernel already running")
            return
        
        self.is_running = True
        logger.info("UCKernel started")
        
        # Start background metrics collection thread
        metrics_thread = threading.Thread(target=self._collect_metrics, daemon=True)
        metrics_thread.start()
        # Start task worker thread
        if not self._task_worker_running:
            self._task_worker_running = True
            self._task_worker_thread = threading.Thread(target=self._task_worker, daemon=True)
            self._task_worker_thread.start()
    
    def stop(self) -> None:
        """Stop the kernel."""
        self.is_running = False
        # stop the task worker
        self._task_worker_running = False
        if self._task_worker_thread:
            self._task_worker_thread.join(timeout=1.0)
        logger.info("UCKernel stopped")
    
    def _collect_metrics(self) -> None:
        """Background thread: collect system metrics every 5 seconds."""
        while self.is_running:
            try:
                tasks = self.task_queue.list_tasks()
                metrics = Metrics(
                    tasks_total=len(tasks),
                    tasks_running=len([t for t in tasks if t.status == TaskStatus.RUNNING]),
                    tasks_completed=len([t for t in tasks if t.status == TaskStatus.COMPLETED]),
                    tasks_failed=len([t for t in tasks if t.status == TaskStatus.FAILED]),
                    active_agents=list(self.agents.keys())
                )
                self.metrics.record(metrics)
            except Exception as e:
                logger.error(f"Error collecting metrics: {e}")
            
            time.sleep(5)


# Singleton instance
_uck_instance: Optional[UCKernel] = None


def get_kernel(config: Optional[Dict[str, Any]] = None) -> UCKernel:
    """Get or create the UCK Kernel singleton."""
    global _uck_instance
    if _uck_instance is None:
        _uck_instance = UCKernel(config)
    return _uck_instance


if __name__ == "__main__":
    # Example usage
    kernel = get_kernel()
    kernel.start()
    
    # Register some agents
    kernel.register_agent("senior-1", "Senior", {"budget": 500})
    kernel.register_agent("junior-1", "Junior", {"budget": 300})
    kernel.register_agent("sentinel-1", "Sentinel", {"role": "monitor"})
    
    # Submit a task
    task_id = kernel.submit_task("Test Task", "Senior", {"message": "Hello from UCK"})
    print(f"Submitted task: {task_id}")
    
    # Check status
    print(f"Kernel status: {kernel.get_status()}")
    print(f"Task status: {kernel.get_task_status(task_id)}")
    
    # Let it run for a bit
    time.sleep(2)
    print(f"Metrics: {kernel.get_metrics()}")
    
    kernel.stop()
