"""
Boot orchestrator that initializes kernel, registers shell adapters, and maps LLM cores.
This is a lightweight orchestrator for Phase 1 wiring.
"""
import threading
import time
import logging
from typing import Dict, Any

from uck_kernel import get_kernel
from llm_backends.ollama_core import OllamaLLMCore
from llm_backends.config import LLMConfig
from llm_sockets import BigCPULLM, SmallCPULLM, GPULLM
from shells import WindowsShell, LinuxShell, MacShell, DebianShell

logger = logging.getLogger(__name__)


class BootOrchestrator:
    def __init__(self, kernel, orchestrator=None):
        self.kernel = kernel
        self.orchestrator = orchestrator
        self.shells = {}
        self.llm_cores = {}
        self._running = False
        self._thread = None

    def setup_shells(self):
        logger.info("BootOrchestrator: Setting up shell adapters")
        self.shells['windows'] = WindowsShell()
        self.shells['linux'] = LinuxShell()
        self.shells['mac'] = MacShell()
        self.shells['debian'] = DebianShell()

        # Expose to kernel (simple registration API)
        if hasattr(self.kernel, 'register_shell'):
            for name, shell in self.shells.items():
                try:
                    self.kernel.register_shell(name, shell)
                except Exception:
                    logger.info(f"Kernel does not support shell registration: {name}")

    def setup_llm_cores(self):
        logger.info("BootOrchestrator: Creating LLM cores")
        
        # Load LLM configuration
        try:
            config = LLMConfig.from_file("llm_config.json")
            logger.info(f"BootOrchestrator: Loaded config for backends: {list(config.backends.keys())}")
        except Exception as e:
            logger.warning(f"BootOrchestrator: Could not load config, using defaults: {e}")
            config = LLMConfig()
        
        # Initialize Ollama cores if enabled
        if config.backends.get("ollama", False):
            try:
                logger.info(f"BootOrchestrator: Initializing Ollama cores at {config.ollama.api_url}")
                
                # Create cores for different workload levels
                self.llm_cores['ollama_big'] = OllamaLLMCore(
                    core_id="ollama_big",
                    api_url=config.ollama.api_url,
                    model=config.ollama.models.get("senior", "llama2"),
                    timeout=config.ollama.timeout,
                    max_retries=config.ollama.max_retries
                )
                
                self.llm_cores['ollama_small'] = OllamaLLMCore(
                    core_id="ollama_small",
                    api_url=config.ollama.api_url,
                    model=config.ollama.models.get("junior", "neural-chat"),
                    timeout=config.ollama.timeout,
                    max_retries=config.ollama.max_retries
                )
                
                self.llm_cores['ollama_mid'] = OllamaLLMCore(
                    core_id="ollama_mid",
                    api_url=config.ollama.api_url,
                    model=config.ollama.models.get("sentinel", "mistral"),
                    timeout=config.ollama.timeout,
                    max_retries=config.ollama.max_retries
                )
                
                logger.info("BootOrchestrator: Ollama cores initialized successfully")
            
            except Exception as e:
                logger.warning(f"BootOrchestrator: Failed to initialize Ollama cores: {e}")
                # Fallback to stubs if Ollama unavailable
                logger.info("BootOrchestrator: Falling back to LLM stubs")
                self.llm_cores['big_cpu'] = BigCPULLM()
                self.llm_cores['small_cpu'] = SmallCPULLM()
                self.llm_cores['gpu'] = GPULLM()
        else:
            # Use stubs if Ollama disabled
            logger.info("BootOrchestrator: Ollama disabled, using LLM stubs")
            self.llm_cores['big_cpu'] = BigCPULLM()
            self.llm_cores['small_cpu'] = SmallCPULLM()
            self.llm_cores['gpu'] = GPULLM()

        # Register with kernel if supported
        if hasattr(self.kernel, 'register_llm_core'):
            for name, core in self.llm_cores.items():
                try:
                    self.kernel.register_llm_core(name, core)
                    logger.info(f"BootOrchestrator: Registered LLM core '{name}'")
                except Exception as e:
                    logger.error(f"BootOrchestrator: Failed to register core '{name}': {e}")

    def start_background_metrics(self):
        if self._running:
            return
        self._running = True
        self._thread = threading.Thread(target=self._metrics_loop, daemon=True)
        self._thread.start()

    def _metrics_loop(self):
        logger.info("BootOrchestrator: starting metrics loop")
        while self._running:
            try:
                status = self.kernel.get_status() if self.kernel else {}
                # update orchestrator GUI if present
                if self.orchestrator and hasattr(self.orchestrator, 'update_gui_status'):
                    try:
                        self.orchestrator.update_gui_status(status)
                    except Exception:
                        pass
            except Exception:
                pass
            time.sleep(1.0)

    def stop(self):
        self._running = False
        if self._thread:
            self._thread.join(timeout=1.0)

    def boot(self):
        logger.info("BootOrchestrator: boot sequence started")
        self.setup_shells()
        self.setup_llm_cores()
        self.start_background_metrics()
        logger.info("BootOrchestrator: boot sequence complete")


if __name__ == '__main__':
    k = get_kernel({'context_max_mb': 256})
    bo = BootOrchestrator(k)
    bo.boot()
    time.sleep(2)
    bo.stop()
