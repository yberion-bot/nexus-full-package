"""
Yberion OS REST API Server - v1.0

Core FastAPI application for Phase 1b.
Exposes Yberion OS functionality via HTTP/WebSocket.
"""

import logging
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import json
from datetime import datetime
from typing import Optional, List

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Import routers
from .routes import tasks, cores, routing, agents, system

# Store global references
_kernel_instance = None
_boot_orchestrator = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Startup and shutdown event handler.
    Initializes Yberion OS core on startup.
    """
    logger.info("Starting Yberion OS API Server...")
    
    try:
        # Import after app creation to avoid circular imports
        from boot_orchestrator import BootOrchestrator
        from uck_kernel import UCKKernel
        
        # Initialize kernel and boot orchestrator
        global _kernel_instance, _boot_orchestrator
        _kernel_instance = UCKKernel()
        _boot_orchestrator = BootOrchestrator(_kernel_instance)
        
        # Start boot sequence
        _boot_orchestrator.boot()
        logger.info("Yberion OS kernel initialized successfully")
        
    except Exception as e:
        logger.error(f"Failed to initialize Yberion OS: {e}")
        raise
    
    yield
    
    logger.info("Shutting down Yberion OS API Server...")
    # Cleanup if needed
    if _kernel_instance:
        logger.info("Yberion OS kernel shutdown complete")


# Create FastAPI app with lifespan
app = FastAPI(
    title="Yberion OS API",
    description="REST API for Yberion OS - Real-time LLM Task Orchestration",
    version="1.0.0-beta",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_kernel():
    """Dependency injection for kernel instance."""
    if _kernel_instance is None:
        raise HTTPException(
            status_code=503,
            detail="Yberion OS kernel not initialized"
        )
    return _kernel_instance


def get_boot_orchestrator():
    """Dependency injection for boot orchestrator."""
    if _boot_orchestrator is None:
        raise HTTPException(
            status_code=503,
            detail="Yberion OS boot orchestrator not initialized"
        )
    return _boot_orchestrator


# Include routers
app.include_router(tasks.router, prefix="/api/v1/tasks", tags=["tasks"])
app.include_router(cores.router, prefix="/api/v1/cores", tags=["cores"])
app.include_router(routing.router, prefix="/api/v1/routing", tags=["routing"])
app.include_router(agents.router, prefix="/api/v1/agents", tags=["agents"])
app.include_router(system.router, prefix="/api/v1/system", tags=["system"])


# Root endpoint
@app.get("/")
async def root():
    """API root endpoint."""
    return {
        "name": "Yberion OS API",
        "version": "1.0.0-beta",
        "description": "REST API for real-time LLM task orchestration",
        "docs": "/docs",
        "openapi": "/openapi.json"
    }


@app.get("/health")
async def health_check(kernel = Depends(get_kernel)):
    """Quick health check endpoint."""
    try:
        # Check if kernel is responsive
        cores = kernel.llm_cores if hasattr(kernel, 'llm_cores') else {}
        return {
            "status": "healthy",
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "cores_available": len(cores)
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(status_code=503, detail="Service unavailable")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info",
        reload=False
    )
