"""
LLM Core management routes.

Endpoints for querying core status, health, and metrics.
"""

import logging
from fastapi import APIRouter, HTTPException
from datetime import datetime
import time

from ..models import (
    CoreResponse, CoreListResponse, CoreMetrics, CoreStatus,
    HealthCheckResponse, AllCoresHealthResponse, AggregatedMetricsResponse
)

logger = logging.getLogger(__name__)
router = APIRouter()

_startup_time = time.time()


def _get_kernel():
    """Get kernel instance."""
    from ..main import _kernel_instance
    if _kernel_instance is None:
        raise HTTPException(status_code=503, detail="Kernel not initialized")
    return _kernel_instance


@router.get("", response_model=CoreListResponse)
async def list_cores():
    """List all available LLM cores."""
    try:
        kernel = _get_kernel()
        cores_dict = kernel.llm_cores if hasattr(kernel, 'llm_cores') else {}
        
        cores = []
        for core_id, core_instance in cores_dict.items():
            # Get metrics from core
            status = CoreStatus.HEALTHY
            try:
                core_status = core_instance.get_status() if hasattr(core_instance, 'get_status') else {}
            except:
                core_status = {}
                status = CoreStatus.OFFLINE
            
            metrics = CoreMetrics(
                tasks_executed=core_status.get('tasks_executed', 0),
                tasks_failed=core_status.get('tasks_failed', 0),
                success_rate=core_status.get('success_rate', 100.0),
                total_tokens_processed=core_status.get('total_tokens_used', 0),
                avg_latency_ms=core_status.get('avg_latency_ms', 0.0)
            )
            
            core_resp = CoreResponse(
                core_id=core_id,
                type=getattr(core_instance, 'core_type', 'unknown'),
                model=getattr(core_instance, 'model', 'unknown'),
                status=status,
                metrics=metrics
            )
            cores.append(core_resp)
        
        return CoreListResponse(cores=cores, total=len(cores))
        
    except Exception as e:
        logger.error(f"Error listing cores: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{core_id}", response_model=CoreResponse)
async def get_core(core_id: str):
    """Get details of a specific core."""
    try:
        kernel = _get_kernel()
        cores_dict = kernel.llm_cores if hasattr(kernel, 'llm_cores') else {}
        
        if core_id not in cores_dict:
            raise HTTPException(status_code=404, detail=f"Core {core_id} not found")
        
        core_instance = cores_dict[core_id]
        
        status = CoreStatus.HEALTHY
        try:
            core_status = core_instance.get_status() if hasattr(core_instance, 'get_status') else {}
        except:
            core_status = {}
            status = CoreStatus.OFFLINE
        
        metrics = CoreMetrics(
            tasks_executed=core_status.get('tasks_executed', 0),
            tasks_failed=core_status.get('tasks_failed', 0),
            success_rate=core_status.get('success_rate', 100.0),
            total_tokens_processed=core_status.get('total_tokens_used', 0),
            avg_latency_ms=core_status.get('avg_latency_ms', 0.0),
            uptime_seconds=core_status.get('uptime_seconds', 0)
        )
        
        return CoreResponse(
            core_id=core_id,
            type=getattr(core_instance, 'core_type', 'unknown'),
            model=getattr(core_instance, 'model', 'unknown'),
            status=status,
            api_url=getattr(core_instance, 'api_url', None),
            metrics=metrics
        )
        
    except Exception as e:
        logger.error(f"Error getting core {core_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{core_id}/health", response_model=HealthCheckResponse)
async def health_check_core(core_id: str):
    """Health check a specific core."""
    try:
        kernel = _get_kernel()
        cores_dict = kernel.llm_cores if hasattr(kernel, 'llm_cores') else {}
        
        if core_id not in cores_dict:
            raise HTTPException(status_code=404, detail=f"Core {core_id} not found")
        
        core_instance = cores_dict[core_id]
        
        start_time = time.time()
        try:
            if hasattr(core_instance, 'health_check'):
                result = core_instance.health_check()
            else:
                result = {"status": "unknown"}
            response_time = int((time.time() - start_time) * 1000)
            
            healthy = result.get('status') == 'healthy' or result.get('healthy', False)
        except Exception as e:
            logger.warning(f"Health check failed for {core_id}: {e}")
            response_time = int((time.time() - start_time) * 1000)
            healthy = False
        
        return HealthCheckResponse(
            healthy=healthy,
            response_time_ms=response_time,
            timestamp=datetime.utcnow()
        )
        
    except Exception as e:
        logger.error(f"Error health checking core {core_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health/all", response_model=AllCoresHealthResponse)
async def health_check_all_cores():
    """Health check all cores."""
    try:
        kernel = _get_kernel()
        cores_dict = kernel.llm_cores if hasattr(kernel, 'llm_cores') else {}
        
        checks = []
        healthy_count = 0
        
        for core_id, core_instance in cores_dict.items():
            start_time = time.time()
            try:
                if hasattr(core_instance, 'health_check'):
                    result = core_instance.health_check()
                else:
                    result = {"status": "unknown"}
                response_time = int((time.time() - start_time) * 1000)
                
                healthy = result.get('status') == 'healthy' or result.get('healthy', False)
                if healthy:
                    healthy_count += 1
                
                checks.append({
                    "core_id": core_id,
                    "healthy": healthy,
                    "response_time_ms": response_time
                })
            except Exception as e:
                logger.warning(f"Health check failed for {core_id}: {e}")
                response_time = int((time.time() - start_time) * 1000)
                checks.append({
                    "core_id": core_id,
                    "healthy": False,
                    "response_time_ms": response_time,
                    "error": str(e)
                })
        
        all_healthy = healthy_count == len(cores_dict) and len(cores_dict) > 0
        
        return AllCoresHealthResponse(
            all_healthy=all_healthy,
            cores_healthy=healthy_count,
            cores_total=len(cores_dict),
            timestamp=datetime.utcnow(),
            checks=checks
        )
        
    except Exception as e:
        logger.error(f"Error health checking all cores: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/metrics/aggregated", response_model=AggregatedMetricsResponse)
async def get_aggregated_metrics():
    """Get aggregated metrics across all cores."""
    try:
        kernel = _get_kernel()
        
        # Use LLMCoreManager if available
        if hasattr(kernel, 'llm_manager'):
            manager_metrics = kernel.llm_manager.get_aggregated_metrics()
            uptime = int(time.time() - _startup_time)
            
            return AggregatedMetricsResponse(
                total_tasks=manager_metrics.get('total_tasks', 0),
                total_successes=manager_metrics.get('total_successes', 0),
                total_failures=manager_metrics.get('total_failures', 0),
                success_rate=manager_metrics.get('success_rate', 100.0),
                total_tokens_processed=manager_metrics.get('total_tokens', 0),
                avg_latency_ms=manager_metrics.get('avg_latency_ms', 0.0),
                uptime_seconds=uptime,
                cores_healthy=manager_metrics.get('cores_healthy', 0),
                cores_total=manager_metrics.get('cores_total', 0)
            )
        else:
            # Fallback: aggregate from individual cores
            cores_dict = kernel.llm_cores if hasattr(kernel, 'llm_cores') else {}
            
            total_tasks = 0
            total_tokens = 0
            latencies = []
            cores_total = len(cores_dict)
            cores_healthy = 0
            
            for core_instance in cores_dict.values():
                try:
                    if hasattr(core_instance, 'get_status'):
                        status = core_instance.get_status()
                        total_tasks += status.get('tasks_executed', 0)
                        total_tokens += status.get('total_tokens_used', 0)
                        lat = status.get('avg_latency_ms', 0)
                        if lat > 0:
                            latencies.append(lat)
                        cores_healthy += 1
                except:
                    pass
            
            avg_latency = sum(latencies) / len(latencies) if latencies else 0.0
            uptime = int(time.time() - _startup_time)
            
            return AggregatedMetricsResponse(
                total_tasks=total_tasks,
                total_tokens_processed=total_tokens,
                avg_latency_ms=avg_latency,
                uptime_seconds=uptime,
                cores_healthy=cores_healthy,
                cores_total=cores_total
            )
        
    except Exception as e:
        logger.error(f"Error getting aggregated metrics: {e}")
        raise HTTPException(status_code=500, detail=str(e))
