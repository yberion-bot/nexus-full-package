"""
Ollama LLM Core Implementation

Wraps Ollama API for local inference execution.
Supports all models available in Ollama (llama2, mistral, neural-chat, etc.)
"""

import requests
import json
import logging
import time
from typing import Dict, Any, Optional, Generator
from datetime import datetime

logger = logging.getLogger("OllamaCoreModule")


class OllamaLLMCore:
    """
    LLM Core backend for Ollama local inference.
    
    Provides unified interface matching UCKKernel LLM core expectations:
    - execute_task(task_payload) -> Dict with result, latency, tokens
    - health_check() -> bool
    - get_status() -> Dict
    """
    
    def __init__(self, 
                 core_id: str,
                 api_url: str = "http://localhost:11434",
                 model: str = "llama2",
                 timeout: int = 60,
                 max_retries: int = 3):
        """
        Initialize Ollama LLM core.
        
        Args:
            core_id: Unique identifier (e.g., "ollama_big", "ollama_small")
            api_url: Ollama API endpoint
            model: Model name (e.g., "llama2", "mistral", "neural-chat")
            timeout: Request timeout in seconds
            max_retries: Max retry attempts for failed requests
        """
        self.core_id = core_id
        self.api_url = api_url.rstrip('/')
        self.model = model
        self.timeout = timeout
        self.max_retries = max_retries
        
        # Metrics
        self.tasks_executed = 0
        self.tasks_failed = 0
        self.total_tokens_used = 0
        self.start_time = datetime.now()
        
        # Verify connectivity on init
        self.is_available = False
        try:
            self._health_check()
            self.is_available = True
            logger.info(f"OllamaCoreModule: {core_id} initialized with model '{model}' at {api_url}")
        except Exception as e:
            logger.warning(f"OllamaCoreModule: {core_id} initialization warning: {e}")
    
    def _health_check(self) -> bool:
        """
        Check Ollama connectivity and model availability.
        
        Returns:
            True if Ollama is reachable and model is available
        
        Raises:
            Exception if health check fails
        """
        try:
            response = requests.get(
                f"{self.api_url}/api/tags",
                timeout=5
            )
            response.raise_for_status()
            
            data = response.json()
            models = [m.get("name", "").split(":")[0] for m in data.get("models", [])]
            
            if self.model not in models:
                raise ValueError(f"Model '{self.model}' not found in Ollama. Available: {models}")
            
            logger.debug(f"OllamaCoreModule: {self.core_id} health check passed")
            return True
        except requests.exceptions.ConnectionError:
            raise Exception(f"Cannot connect to Ollama at {self.api_url}")
        except Exception as e:
            raise Exception(f"Ollama health check failed: {e}")
    
    def execute_task(self, task_payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a task using Ollama inference.
        
        Args:
            task_payload: Dict with keys:
                - "task_id": str (for tracking)
                - "input": str (the prompt/query)
                - "archetype": str (senior/junior/sentinel/gitAgent)
                - Optional: "temperature": float, "max_tokens": int
        
        Returns:
            Dict with:
                - "result": str (the generated response)
                - "tokens_used": int
                - "latency_seconds": float
                - "model": str
                - "core_id": str
        
        Raises:
            Exception if execution fails after retries
        """
        task_id = task_payload.get("task_id", "unknown")
        input_prompt = task_payload.get("input", "")
        temperature = task_payload.get("temperature", 0.7)
        max_tokens = task_payload.get("max_tokens", 500)
        
        if not input_prompt:
            raise ValueError("Task payload missing 'input' field")
        
        start_time = time.time()
        
        for attempt in range(self.max_retries):
            try:
                logger.debug(f"OllamaCoreModule: {task_id} attempt {attempt + 1}/{self.max_retries}")
                
                response = requests.post(
                    f"{self.api_url}/api/generate",
                    json={
                        "model": self.model,
                        "prompt": input_prompt,
                        "stream": False,
                        "temperature": temperature,
                        "num_predict": max_tokens,
                    },
                    timeout=self.timeout
                )
                response.raise_for_status()
                
                data = response.json()
                result_text = data.get("response", "")
                completion_tokens = data.get("eval_count", 0)
                prompt_tokens = data.get("prompt_eval_count", 0)
                total_tokens = completion_tokens + prompt_tokens
                
                latency = time.time() - start_time
                
                self.tasks_executed += 1
                self.total_tokens_used += total_tokens
                
                result = {
                    "result": result_text.strip(),
                    "tokens_used": total_tokens,
                    "prompt_tokens": prompt_tokens,
                    "completion_tokens": completion_tokens,
                    "latency_seconds": round(latency, 2),
                    "model": self.model,
                    "core_id": self.core_id,
                    "task_id": task_id,
                }
                
                logger.info(
                    f"OllamaCoreModule: {task_id} completed "
                    f"({total_tokens} tokens, {latency:.2f}s)"
                )
                
                return result
            
            except requests.exceptions.Timeout:
                logger.warning(f"OllamaCoreModule: {task_id} timeout on attempt {attempt + 1}")
                if attempt == self.max_retries - 1:
                    self.tasks_failed += 1
                    raise Exception(f"Ollama timeout after {self.max_retries} retries")
                time.sleep(1)  # Wait before retry
            
            except requests.exceptions.ConnectionError as e:
                logger.warning(f"OllamaCoreModule: {task_id} connection error: {e}")
                if attempt == self.max_retries - 1:
                    self.tasks_failed += 1
                    raise Exception("Ollama connection failed")
                time.sleep(1)
            
            except Exception as e:
                logger.error(f"OllamaCoreModule: {task_id} error: {e}")
                if attempt == self.max_retries - 1:
                    self.tasks_failed += 1
                    raise
                time.sleep(1)
        
        raise Exception("Execution failed after all retries")
    
    def execute_task_streaming(self, task_payload: Dict[str, Any]) -> Generator[str, None, None]:
        """
        Execute task with streaming response (for live progress).
        
        Yields chunks of text as they arrive from Ollama.
        
        Args:
            task_payload: Same as execute_task
        
        Yields:
            str: Response chunks
        """
        task_id = task_payload.get("task_id", "unknown")
        input_prompt = task_payload.get("input", "")
        temperature = task_payload.get("temperature", 0.7)
        
        try:
            response = requests.post(
                f"{self.api_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": input_prompt,
                    "stream": True,
                    "temperature": temperature,
                },
                timeout=self.timeout,
                stream=True
            )
            response.raise_for_status()
            
            full_response = ""
            for line in response.iter_lines():
                if line:
                    try:
                        data = json.loads(line)
                        chunk = data.get("response", "")
                        full_response += chunk
                        yield chunk
                    except json.JSONDecodeError:
                        continue
            
            self.tasks_executed += 1
            logger.info(f"OllamaCoreModule: {task_id} streaming completed")
        
        except Exception as e:
            self.tasks_failed += 1
            logger.error(f"OllamaCoreModule: {task_id} streaming error: {e}")
            raise
    
    def health_check(self) -> bool:
        """Public health check method (matches UCKKernel interface)."""
        try:
            self._health_check()
            return True
        except Exception as e:
            logger.warning(f"OllamaCoreModule: {self.core_id} health check failed: {e}")
            return False
    
    def get_status(self) -> Dict[str, Any]:
        """
        Get core status and metrics.
        
        Returns:
            Dict with status, tasks executed, error rate, uptime, etc.
        """
        uptime = (datetime.now() - self.start_time).total_seconds()
        success_rate = 0
        if self.tasks_executed > 0:
            success_rate = round(
                (self.tasks_executed - self.tasks_failed) / self.tasks_executed * 100,
                2
            )
        
        return {
            "core_id": self.core_id,
            "model": self.model,
            "status": "online" if self.is_available else "offline",
            "tasks_executed": self.tasks_executed,
            "tasks_failed": self.tasks_failed,
            "success_rate": success_rate,
            "total_tokens": self.total_tokens_used,
            "uptime_seconds": round(uptime, 2),
            "api_url": self.api_url,
        }
    
    def __repr__(self) -> str:
        return (
            f"OllamaLLMCore(id={self.core_id}, model={self.model}, "
            f"tasks={self.tasks_executed}, available={self.is_available})"
        )
