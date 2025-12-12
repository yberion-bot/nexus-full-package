"""
Yberion OS Main Orchestrator
=============================
Unified entry point: integrates UCK Kernel + GUI + Agent Framework.

This is the primary launcher for Yberion OS. It:
1. Initializes the UCK Kernel
2. Registers built-in agents
3. Launches the GUI
4. Coordinates all components
"""

import sys
import time
import logging
import argparse
import threading
from pathlib import Path
from typing import Optional, Dict, Any

# Import UCK Kernel
from uck_kernel import get_kernel, UCKernel
from boot_orchestrator import BootOrchestrator
from task_progress_bridge import TaskProgressBridge

# Import GUI (with fallback if PyQt5 not available)
try:
    from yberion_os_gui import YberionOSGUI, PYQT_AVAILABLE
except ImportError:
    PYQT_AVAILABLE = False
    YberionOSGUI = None

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] YBERION OS [%(levelname)s]: %(message)s',
    handlers=[
        logging.FileHandler('yberion_os.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

# Fix Unicode encoding in Windows console
import io
if sys.platform == 'win32':
    try:
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    except:
        pass
logger = logging.getLogger(__name__)


class YberionOSOrchestrator:
    """
    Central orchestrator for Yberion OS.
    
    Manages lifecycle of:
    - UCK Kernel
    - GUI
    - Agent registration
    - System startup/shutdown
    """
    
    def __init__(self, headless: bool = False):
        self.headless = headless
        self.kernel: Optional[UCKernel] = None
        self.gui: Optional[YberionOSGUI] = None
        self.boot: Optional[BootOrchestrator] = None
        self.progress_bridge: Optional[TaskProgressBridge] = None
        self.is_running = False
        self.agents_config = self._default_agents()
        
        logger.info(f"Yberion OS Orchestrator initialized (headless={headless})")
    
    def _default_agents(self) -> Dict[str, Dict[str, Any]]:
        """Default agent configurations."""
        return {
            "senior-1": {
                "archetype": "Senior",
                "config": {
                    "budget": 500,
                    "role": "validator",
                    "priority": "high"
                }
            },
            "junior-1": {
                "archetype": "Junior",
                "config": {
                    "budget": 300,
                    "role": "generator",
                    "priority": "normal"
                }
            },
            "sentinel-1": {
                "archetype": "Sentinel",
                "config": {
                    "role": "monitor",
                    "priority": "high"
                }
            },
            "git-agent-1": {
                "archetype": "GitAgent",
                "config": {
                    "role": "version_control",
                    "priority": "normal"
                }
            }
        }
    
    def initialize_kernel(self) -> None:
        """Initialize the UCK Kernel."""
        try:
            logger.info("Initializing UCK Kernel...")
            
            kernel_config = {
                "context_max_mb": 512,
                "num_workers": 4,
            }
            
            self.kernel = get_kernel(config=kernel_config)
            self.kernel.start()
            # Boot orchestrator will wire shells and LLM cores
            try:
                self.boot = BootOrchestrator(self.kernel, orchestrator=self)
                self.boot.boot()
            except Exception:
                logger.info("BootOrchestrator not available or failed to start")
            
            logger.info("✓ UCK Kernel initialized")
        except Exception as e:
            logger.error(f"Failed to initialize kernel: {e}")
            raise
    
    def register_agents(self) -> None:
        """Register default agents with the kernel."""
        if not self.kernel:
            logger.error("Kernel not initialized; cannot register agents")
            return
        
        try:
            logger.info("Registering agents...")
            
            for agent_id, agent_info in self.agents_config.items():
                self.kernel.register_agent(
                    agent_id=agent_id,
                    archetype=agent_info["archetype"],
                    config=agent_info["config"]
                )
            
            logger.info(f"✓ Registered {len(self.agents_config)} agents")
        except Exception as e:
            logger.error(f"Failed to register agents: {e}")
            raise
    
    def initialize_gui(self) -> None:
        """Initialize the GUI (if PyQt5 available and not headless)."""
        if self.headless:
            logger.info("Headless mode: skipping GUI initialization")
            return
        
        if not PYQT_AVAILABLE:
            logger.warning("PyQt5 not available; running in headless mode")
            logger.info("To enable GUI, install PyQt5: pip install PyQt5")
            self.headless = True
            return
        
        try:
            logger.info("Initializing GUI...")
            
            from PyQt5.QtWidgets import QApplication
            import sys
            
            # Check if QApplication already exists (for REPL/Jupyter)
            app = QApplication.instance()
            if app is None:
                app = QApplication(sys.argv)
            # Keep a reference to the QApplication to prevent it being
            # garbage collected which can delete Qt objects unexpectedly.
            self._app = app

            self.gui = YberionOSGUI(orchestrator=self)
            
            logger.info("✓ GUI initialized")
        except Exception as e:
            logger.error(f"Failed to initialize GUI: {e}")
            logger.warning("Continuing in headless mode")
            self.headless = True
    
    def start(self) -> None:
        """Start Yberion OS."""
        try:
            if self.is_running:
                logger.warning("Yberion OS already running")
                return
            
            logger.info("=" * 60)
            logger.info("Starting Yberion OS...")
            logger.info("=" * 60)
            
            # Initialize components
            self.initialize_kernel()
            self.register_agents()
            self.initialize_gui()
            
            self.is_running = True
            
            # Log status
            if self.kernel:
                status = self.kernel.get_status()
                logger.info(f"Kernel Status: {status}")
            
            logger.info("=" * 60)
            logger.info("✓ Yberion OS startup complete!")
            logger.info("=" * 60)
            
            # Start progress bridge if GUI available
            if self.gui and self.kernel:
                self.progress_bridge = TaskProgressBridge(self.kernel, gui_refresh_callback=self.gui.on_task_status_update)
                self.progress_bridge.start()
            
            # Show GUI if available
            if self.gui:
                self.gui.show()
                # Run the event loop using stored app reference if present
                app = getattr(self, '_app', None) or QApplication.instance()
                sys.exit(app.exec_())
            else:
                # Headless mode: run background thread
                self._run_headless()
        
        except Exception as e:
            logger.error(f"Failed to start Yberion OS: {e}", exc_info=True)
            self.stop()
            raise
    
    def stop(self) -> None:
        """Stop Yberion OS."""
        try:
            logger.info("Shutting down Yberion OS...")
            
            # Stop progress bridge first
            if self.progress_bridge:
                try:
                    self.progress_bridge.stop()
                except Exception:
                    pass
            
            if self.kernel:
                self.kernel.stop()
                logger.info("✓ Kernel stopped")
            # Stop boot orchestrator if running
            if self.boot:
                try:
                    self.boot.stop()
                except Exception:
                    pass
            
            self.is_running = False
            logger.info("✓ Yberion OS shutdown complete")
        
        except Exception as e:
            logger.error(f"Error during shutdown: {e}")
    
    def _run_headless(self) -> None:
        """Run in headless mode (background service)."""
        logger.info("Running in headless mode. Press Ctrl+C to stop.")
        
        try:
            while self.is_running:
                time.sleep(1)
        except KeyboardInterrupt:
            logger.info("\nReceived interrupt signal")
            self.stop()
    
    def submit_task(self, name: str, archetype: str, payload: Dict[str, Any]) -> str:
        """Submit a task to the kernel."""
        if not self.kernel:
            raise RuntimeError("Kernel not initialized")
        return self.kernel.submit_task(name, archetype, payload)
    
    def get_kernel_status(self) -> Dict[str, Any]:
        """Get kernel status."""
        if not self.kernel:
            return {}
        return self.kernel.get_status()
    
    def get_metrics(self) -> Dict[str, Any]:
        """Get system metrics."""
        if not self.kernel:
            return {}
        return self.kernel.get_metrics()


# Global orchestrator instance
_orchestrator: Optional[YberionOSOrchestrator] = None


def get_orchestrator(headless: bool = False) -> YberionOSOrchestrator:
    """Get or create the orchestrator singleton."""
    global _orchestrator
    if _orchestrator is None:
        _orchestrator = YberionOSOrchestrator(headless=headless)
    return _orchestrator


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Yberion OS - Unified Operating System with UCK Kernel"
    )
    parser.add_argument(
        "--headless",
        action="store_true",
        help="Run without GUI (background service mode)"
    )
    parser.add_argument(
        "--log-level",
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="Logging level"
    )
    
    args = parser.parse_args()
    
    # Set log level
    logging.getLogger().setLevel(getattr(logging, args.log_level))
    
    # Create and start orchestrator
    orchestrator = get_orchestrator(headless=args.headless)
    orchestrator.start()


if __name__ == "__main__":
    main()
