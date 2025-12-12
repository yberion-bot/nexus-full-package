"""
Routing management routes.

Endpoints for querying and managing LLM core routing rules.
"""

import logging
from fastapi import APIRouter, HTTPException

from ..models import (
    RoutingRulesRequest, RoutingRulesResponse,
    RoutingTestRequest, RoutingTestResponse
)

logger = logging.getLogger(__name__)
router = APIRouter()

# Default routing rules (backed by config)
_routing_rules = {
    "senior": "ollama_big",
    "junior": "ollama_small",
    "sentinel": "ollama_mid",
    "gitAgent": "ollama_small"
}


def _get_kernel():
    """Get kernel instance."""
    from ..main import _kernel_instance
    if _kernel_instance is None:
        raise HTTPException(status_code=503, detail="Kernel not initialized")
    return _kernel_instance


@router.get("/rules", response_model=RoutingRulesResponse)
async def get_routing_rules():
    """Get current routing rules."""
    try:
        kernel = _get_kernel()
        
        # Get from manager if available
        if hasattr(kernel, 'llm_manager') and hasattr(kernel.llm_manager, 'routing_rules'):
            rules = kernel.llm_manager.routing_rules or _routing_rules
        else:
            rules = _routing_rules
        
        return RoutingRulesResponse(
            rules=rules,
            fallback_strategy="healthy_first"
        )
        
    except Exception as e:
        logger.error(f"Error getting routing rules: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/rules", response_model=RoutingRulesResponse)
async def update_routing_rules(request: RoutingRulesRequest):
    """Update routing rules."""
    try:
        kernel = _get_kernel()
        
        # Update global rules
        global _routing_rules
        _routing_rules.update(request.rules)
        
        # Update manager if available
        if hasattr(kernel, 'llm_manager') and hasattr(kernel.llm_manager, 'set_routing_rule'):
            for archetype, core_id in request.rules.items():
                kernel.llm_manager.set_routing_rule(archetype, core_id)
        
        logger.info(f"Routing rules updated: {request.rules}")
        
        return RoutingRulesResponse(
            rules=_routing_rules,
            fallback_strategy="healthy_first"
        )
        
    except Exception as e:
        logger.error(f"Error updating routing rules: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/test", response_model=RoutingTestResponse)
async def test_routing(request: RoutingTestRequest):
    """Test routing decision for a hypothetical task."""
    try:
        kernel = _get_kernel()
        cores_dict = kernel.llm_cores if hasattr(kernel, 'llm_cores') else {}
        
        selected_core = None
        reason = "unknown"
        core_healthy = False
        estimated_latency = 0.0
        
        # Try explicit preference first
        if request.core_preference and request.core_preference in cores_dict:
            selected_core = request.core_preference
            reason = "explicit_preference"
        
        # Try archetype routing
        if not selected_core and request.archetype in _routing_rules:
            core_id = _routing_rules[request.archetype]
            if core_id in cores_dict:
                selected_core = core_id
                reason = "archetype_routing_rule"
        
        # Fallback to first available healthy core
        if not selected_core:
            for core_id, core_instance in cores_dict.items():
                try:
                    if hasattr(core_instance, 'health_check'):
                        health = core_instance.health_check()
                        if health.get('status') == 'healthy' or health.get('healthy', False):
                            selected_core = core_id
                            reason = "fallback_healthy"
                            break
                except:
                    pass
        
        # If still no selection, use first core
        if not selected_core and cores_dict:
            selected_core = list(cores_dict.keys())[0]
            reason = "fallback_first"
        
        # Check health and get latency estimate
        if selected_core and selected_core in cores_dict:
            core_instance = cores_dict[selected_core]
            try:
                if hasattr(core_instance, 'health_check'):
                    health = core_instance.health_check()
                    core_healthy = health.get('status') == 'healthy' or health.get('healthy', False)
                if hasattr(core_instance, 'get_status'):
                    status = core_instance.get_status()
                    estimated_latency = float(status.get('avg_latency_ms', 0))
            except:
                pass
        
        if not selected_core:
            raise HTTPException(status_code=503, detail="No cores available")
        
        return RoutingTestResponse(
            selected_core=selected_core,
            reason=reason,
            core_healthy=core_healthy,
            estimated_latency_ms=estimated_latency
        )
        
    except Exception as e:
        logger.error(f"Error testing routing: {e}")
        raise HTTPException(status_code=500, detail=str(e))
