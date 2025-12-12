"""
Agent management routes.

Endpoints for querying agent information and performance.
"""

import logging
from fastapi import APIRouter, HTTPException

from ..models import (
    AgentResponse, AgentListResponse, AgentMetrics
)

logger = logging.getLogger(__name__)
router = APIRouter()

# Agent definitions
AGENTS = {
    "senior": {
        "name": "senior",
        "archetype": "senior",
        "description": "Senior developer LLM - complex analysis and architecture",
        "default_cores": ["ollama_big"]
    },
    "junior": {
        "name": "junior",
        "archetype": "junior",
        "description": "Junior developer LLM - code generation and simple tasks",
        "default_cores": ["ollama_small"]
    },
    "sentinel": {
        "name": "sentinel",
        "archetype": "sentinel",
        "description": "Sentinel agent - monitoring and security",
        "default_cores": ["ollama_mid"]
    },
    "gitAgent": {
        "name": "gitAgent",
        "archetype": "gitAgent",
        "description": "Git integration agent - repository analysis",
        "default_cores": ["ollama_small"]
    }
}


def _get_kernel():
    """Get kernel instance."""
    from ..main import _kernel_instance
    if _kernel_instance is None:
        raise HTTPException(status_code=503, detail="Kernel not initialized")
    return _kernel_instance


def _get_agent_metrics(archetype: str):
    """Get metrics for an agent based on its archetype."""
    try:
        kernel = _get_kernel()
        
        # Get cores assigned to this archetype
        from .routing import _routing_rules
        core_id = _routing_rules.get(archetype)
        cores_dict = kernel.llm_cores if hasattr(kernel, 'llm_cores') else {}
        
        if core_id and core_id in cores_dict:
            core_instance = cores_dict[core_id]
            if hasattr(core_instance, 'get_status'):
                status = core_instance.get_status()
                return AgentMetrics(
                    tasks_executed=status.get('tasks_executed', 0),
                    success_rate=status.get('success_rate', 100.0),
                    avg_task_time_ms=status.get('avg_latency_ms', 0.0),
                    total_tokens_processed=status.get('total_tokens_used', 0)
                )
    except:
        pass
    
    return AgentMetrics()


@router.get("", response_model=AgentListResponse)
async def list_agents():
    """List all agents."""
    try:
        agents = []
        for agent_info in AGENTS.values():
            metrics = _get_agent_metrics(agent_info["archetype"])
            
            agent = AgentResponse(
                name=agent_info["name"],
                archetype=agent_info["archetype"],
                description=agent_info["description"],
                assigned_cores=agent_info["default_cores"],
                metrics=metrics
            )
            agents.append(agent)
        
        return AgentListResponse(agents=agents, total=len(agents))
        
    except Exception as e:
        logger.error(f"Error listing agents: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{agent_name}", response_model=AgentResponse)
async def get_agent(agent_name: str):
    """Get details of a specific agent."""
    try:
        if agent_name not in AGENTS:
            raise HTTPException(status_code=404, detail=f"Agent {agent_name} not found")
        
        agent_info = AGENTS[agent_name]
        metrics = _get_agent_metrics(agent_info["archetype"])
        
        return AgentResponse(
            name=agent_info["name"],
            archetype=agent_info["archetype"],
            description=agent_info["description"],
            assigned_cores=agent_info["default_cores"],
            metrics=metrics
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting agent {agent_name}: {e}")
        raise HTTPException(status_code=500, detail=str(e))
