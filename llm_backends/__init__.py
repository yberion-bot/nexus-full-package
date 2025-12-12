"""
LLM Backends Module
Provides unified interface for local and remote LLM cores.

Available Backends:
- Ollama: Local inference (llama2, mistral, neural-chat, etc.)
- OpenAI: Remote inference (GPT-3.5, GPT-4)
- Claude: Remote inference (Claude, Claude-2)
"""

from .ollama_core import OllamaLLMCore
from .config import OllamaConfig, LLMConfig
from .manager import LLMCoreManager

__all__ = [
    "OllamaLLMCore",
    "OllamaConfig",
    "LLMConfig",
    "LLMCoreManager",
]
