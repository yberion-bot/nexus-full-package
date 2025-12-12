"""
Task Progress Bridge - real-time monitoring of task execution for GUI.
Polls kernel task status and triggers GUI refresh callbacks.
"""
import threading
import time
import logging
from typing import Dict, Any, Callable, Optional

logger = logging.getLogger(__name__)


class TaskProgressBridge:
    """
    Monitors kernel task status and calls a GUI refresh callback periodically.
    Runs in a background thread to avoid blocking the UI.
    """

    def __init__(self, kernel, gui_refresh_callback: Optional[Callable[[Dict[str, Dict[str, Any]]], None]] = None):
        """
        Initialize the progress bridge.

        Args:
            kernel: UCKernel instance to poll for task status
            gui_refresh_callback: Optional callback to call with task status updates
        """
        self.kernel = kernel
        self.gui_refresh_callback = gui_refresh_callback
        self._running = False
        self._thread: Optional[threading.Thread] = None
        self.last_tasks_status: Dict[str, Dict[str, Any]] = {}

    def start(self) -> None:
        """Start the progress bridge background thread."""
        if self._running:
            return
        self._running = True
        self._thread = threading.Thread(target=self._update_loop, daemon=True)
        self._thread.start()
        logger.info("TaskProgressBridge started")

    def _update_loop(self) -> None:
        """Background loop that polls kernel and calls refresh callback."""
        while self._running:
            try:
                # Get current task status from kernel
                tasks_status = self.kernel.get_tasks_status()
                self.last_tasks_status = tasks_status

                # Call GUI refresh callback if provided
                if self.gui_refresh_callback:
                    try:
                        self.gui_refresh_callback(tasks_status)
                    except Exception as e:
                        logger.error(f"Error in GUI refresh callback: {e}")

                time.sleep(1.0)  # Update interval
            except Exception as e:
                logger.error(f"Error in task progress bridge: {e}")
                time.sleep(1.0)

    def stop(self) -> None:
        """Stop the progress bridge and wait for thread to finish."""
        if not self._running:
            return
        self._running = False
        if self._thread:
            self._thread.join(timeout=2.0)
        logger.info("TaskProgressBridge stopped")

    def get_current_status(self) -> Dict[str, Dict[str, Any]]:
        """Get the last known task status (non-blocking)."""
        return self.last_tasks_status
