"""
LLM Core Manager

Manages registration, selection, and lifecycle of all LLM backends.
Provides single point for task routing and core management.
"""

import logging
from typing import Dict, Any, Optional, List
from datetime import datetime

logger = logging.getLogger("LLMCoreManager")


class LLMCoreManager:
    """
    Manages all LLM cores and provides intelligent routing.
    
    Handles:
    - Core registration and discovery
    - Task routing based on archetype or explicit preference
    - Fallback if primary core unavailable
    - Metrics aggregation across all cores
    """
    
    def __init__(self):
        """Initialize empty core registry."""
        self.cores: Dict[str, Any] = {}
        self.routing_rules: Dict[str, str] = {}
        self.start_time = datetime.now()
        logger.info("LLMCoreManager: initialized")
    
    def register_core(self, core_id: str, core_instance: Any, archetype: Optional[str] = None) -> None:
        """
        Register an LLM core.
        
        Args:
            core_id: Unique identifier (e.g., "ollama_big", "openai_gpt4")
            core_instance: LLM core instance (must have execute_task, health_check, get_status methods)
            archetype: Optional archetype to automatically route (e.g., "senior", "junior")
        
        Raises:
            ValueError if core_id already registered
        """
        if core_id in self.cores:
            raise ValueError(f"Core '{core_id}' already registered")
        
        self.cores[core_id] = core_instance
        logger.info(f"LLMCoreManager: registered core '{core_id}' ({core_instance})")
    
    def set_routing_rule(self, archetype: str, core_id: str) -> None:
        """
        Set routing rule: archetype -> core_id.
        
        Args:
            archetype: Task archetype (e.g., "senior", "junior")
            core_id: Target core ID
        
        Raises:
            KeyError if core_id not registered
        """
        if core_id not in self.cores:
            raise KeyError(f"Core '{core_id}' not registered")
        
        self.routing_rules[archetype] = core_id
        logger.debug(f"LLMCoreManager: routing '{archetype}' -> '{core_id}'")
    
    def select_core_for_task(self, 
                            archetype: str,
                            core_preference: Optional[str] = None) -> Any:
        """
        Select appropriate LLM core for a task.
        
        Priority:
        1. Explicit core_preference (if provided and available)
        2. Routing rule for archetype (if configured)
        3. First available core (fallback)
        4. Raise exception if no cores available
        
        Args:
            archetype: Task archetype (e.g., "senior", "junior")
            core_preference: Optional explicit core choice
        
        Returns:
            LLM core instance
        
        Raises:
            ValueError if no suitable core available
        """
        # Check if cores available
        if not self.cores:
            raise ValueError("No LLM cores registered")
        
        # 1. Try explicit preference
        if core_preference and core_preference in self.cores:
            core = self.cores[core_preference]
            if core.health_check():
                logger.debug(f"LLMCoreManager: selected explicit core '{core_preference}'")
                return core
            else:
                logger.warning(f"LLMCoreManager: preferred core '{core_preference}' unhealthy")
        
        # 2. Try routing rule for archetype
        if archetype in self.routing_rules:
            core_id = self.routing_rules[archetype]
            if core_id in self.cores:
                core = self.cores[core_id]
                if core.health_check():
                    logger.debug(f"LLMCoreManager: selected routed core '{core_id}' for '{archetype}'")
                    return core
                else:
                    logger.warning(f"LLMCoreManager: routed core '{core_id}' unhealthy")
        
        # 3. Try any healthy core
        for core_id, core in self.cores.items():
            try:
                if core.health_check():
                    logger.debug(f"LLMCoreManager: selected fallback core '{core_id}'")
                    return core
            except Exception as e:
                logger.debug(f"LLMCoreManager: core '{core_id}' unhealthy: {e}")
                continue
        
        # 4. All cores unhealthy
        raise ValueError(
            f"No healthy LLM cores available (archetype='{archetype}', "
            f"cores={list(self.cores.keys())})"
        )
    
    def list_cores(self) -> List[str]:
        """Get list of all registered core IDs."""
        return list(self.cores.keys())
    
    def get_core(self, core_id: str) -> Optional[Any]:
        """Get core by ID, or None if not found."""
        return self.cores.get(core_id)
    
    def get_core_status(self, core_id: str) -> Optional[Dict[str, Any]]:
        """Get status dict for a specific core."""
        core = self.cores.get(core_id)
        if core and hasattr(core, 'get_status'):
            return core.get_status()
        return None
    
    def get_all_cores_status(self) -> Dict[str, Dict[str, Any]]:
        """
        Get status for all cores.
        
        Returns:
            Dict mapping core_id -> status dict
        """
        status = {}
        for core_id, core in self.cores.items():
            try:
                if hasattr(core, 'get_status'):
                    status[core_id] = core.get_status()
            except Exception as e:
                logger.warning(f"LLMCoreManager: failed to get status for '{core_id}': {e}")
                status[core_id] = {"status": "error", "error": str(e)}
        
        return status
    
    def get_aggregated_metrics(self) -> Dict[str, Any]:
        """
        Aggregate metrics across all cores.
        
        Returns:
            Dict with total tasks, failure rate, uptime, etc.
        """
        cores_status = self.get_all_cores_status()
        
        total_tasks = sum(cs.get("tasks_executed", 0) for cs in cores_status.values())
        total_failed = sum(cs.get("tasks_failed", 0) for cs in cores_status.values())
        total_tokens = sum(cs.get("total_tokens", 0) for cs in cores_status.values())
        
        success_rate = 0
        if total_tasks > 0:
            success_rate = round((total_tasks - total_failed) / total_tasks * 100, 2)
        
        uptime = (datetime.now() - self.start_time).total_seconds()
        
        return {
            "registered_cores": len(self.cores),
            "healthy_cores": sum(1 for cs in cores_status.values() if cs.get("status") == "online"),
            "total_tasks_executed": total_tasks,
            "total_tasks_failed": total_failed,
            "overall_success_rate": success_rate,
            "total_tokens_used": total_tokens,
            "manager_uptime_seconds": round(uptime, 2),
        }
    
    def __repr__(self) -> str:
        return f"LLMCoreManager(cores={len(self.cores)}, healthy={sum(1 for c in self.cores.values() if getattr(c, 'is_available', False))})"
