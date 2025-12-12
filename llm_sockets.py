"""
LLM socket middleware - lightweight simulation of LLM cores.
Provides BigCPULLM, SmallCPULLM, and GPULLM stubs with simple execution and metrics.
"""
import threading
import time
import uuid
from typing import Dict, Any


class LLMCore:
    def __init__(self, name: str):
        self.name = name
        self.id = str(uuid.uuid4())[:8]
        self.tasks_executed = 0
        self.lock = threading.Lock()

    def execute(self, prompt: str, meta: Dict[str, Any] = None) -> Dict[str, Any]:
        # Simulate execution latency
        with self.lock:
            self.tasks_executed += 1
        time.sleep(0.1)
        return {"core": self.name, "result": f"ok:{prompt[:40]}", "tasks_executed": self.tasks_executed}


class BigCPULLM(LLMCore):
    def __init__(self):
        super().__init__("big-cpu-llm")

    def execute(self, prompt: str, meta: Dict[str, Any] = None) -> Dict[str, Any]:
        # Longer simulated runtime
        time.sleep(0.5)
        return super().execute(prompt, meta)


class SmallCPULLM(LLMCore):
    def __init__(self):
        super().__init__("small-cpu-llm")

    def execute(self, prompt: str, meta: Dict[str, Any] = None) -> Dict[str, Any]:
        # Fast responses
        time.sleep(0.05)
        return super().execute(prompt, meta)


class GPULLM(LLMCore):
    def __init__(self):
        super().__init__("gpu-llm")

    def execute(self, prompt: str, meta: Dict[str, Any] = None) -> Dict[str, Any]:
        # GPU heavy parallel tasks simulated
        time.sleep(0.2)
        return super().execute(prompt, meta)
