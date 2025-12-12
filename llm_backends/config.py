"""
Configuration classes for LLM backends.
Supports environment variables and config file loading.
"""

from dataclasses import dataclass, field
from typing import Dict, Optional
import os
import json


@dataclass
class OllamaConfig:
    """Configuration for Ollama backend."""
    
    api_url: str = field(default_factory=lambda: os.getenv("OLLAMA_API_URL", "http://localhost:11434"))
    """Ollama API endpoint (default: localhost:11434)"""
    
    timeout: int = field(default=60)
    """Request timeout in seconds"""
    
    max_retries: int = field(default=3)
    """Maximum retry attempts for failed requests"""
    
    models: Dict[str, str] = field(default_factory=lambda: {
        "senior": "llama2",
        "junior": "neural-chat",
        "sentinel": "mistral",
        "gitAgent": "neural-chat",
    })
    """Mapping of agent archetypes to Ollama model names"""
    
    stream: bool = field(default=False)
    """Whether to use streaming responses (for progress tracking)"""


@dataclass
class OpenAIConfig:
    """Configuration for OpenAI backend."""
    
    api_key: str = field(default_factory=lambda: os.getenv("OPENAI_API_KEY", ""))
    """OpenAI API key (from env var)"""
    
    base_url: str = field(default="https://api.openai.com/v1")
    """OpenAI API base URL"""
    
    timeout: int = field(default=60)
    """Request timeout in seconds"""
    
    models: Dict[str, str] = field(default_factory=lambda: {
        "senior": "gpt-4",
        "junior": "gpt-3.5-turbo",
        "sentinel": "gpt-4",
        "gitAgent": "gpt-3.5-turbo",
    })
    """Mapping of agent archetypes to OpenAI models"""


@dataclass
class LLMConfig:
    """Master configuration for all LLM backends."""
    
    backends: Dict[str, bool] = field(default_factory=lambda: {
        "ollama": True,
        "openai": False,
        "claude": False,
    })
    """Enabled backends"""
    
    ollama: OllamaConfig = field(default_factory=OllamaConfig)
    """Ollama-specific settings"""
    
    openai: OpenAIConfig = field(default_factory=OpenAIConfig)
    """OpenAI-specific settings"""
    
    routing: Dict[str, str] = field(default_factory=lambda: {
        "senior": "ollama_big",
        "junior": "ollama_small",
        "sentinel": "ollama_mid",
        "gitAgent": "ollama_small",
    })
    """Routing rules: archetype -> core_id"""
    
    @classmethod
    def from_file(cls, filepath: str) -> "LLMConfig":
        """Load configuration from JSON file."""
        if not os.path.exists(filepath):
            return cls()
        
        try:
            with open(filepath, 'r') as f:
                data = json.load(f)
            
            config = cls()
            
            if "backends" in data:
                config.backends.update(data["backends"])
            
            if "ollama" in data:
                ollama_data = data["ollama"]
                config.ollama = OllamaConfig(
                    api_url=ollama_data.get("api_url", config.ollama.api_url),
                    timeout=ollama_data.get("timeout", config.ollama.timeout),
                    max_retries=ollama_data.get("max_retries", config.ollama.max_retries),
                    models=ollama_data.get("models", config.ollama.models),
                    stream=ollama_data.get("stream", config.ollama.stream),
                )
            
            if "routing" in data:
                config.routing.update(data["routing"])
            
            return config
        except Exception as e:
            print(f"Warning: Failed to load config from {filepath}: {e}")
            return cls()
    
    def to_dict(self) -> dict:
        """Convert config to dictionary for JSON serialization."""
        return {
            "backends": self.backends,
            "ollama": {
                "api_url": self.ollama.api_url,
                "timeout": self.ollama.timeout,
                "max_retries": self.ollama.max_retries,
                "models": self.ollama.models,
                "stream": self.ollama.stream,
            },
            "openai": {
                "base_url": self.openai.base_url,
                "timeout": self.openai.timeout,
                "models": self.openai.models,
            },
            "routing": self.routing,
        }
    
    def save_to_file(self, filepath: str) -> None:
        """Save configuration to JSON file."""
        try:
            with open(filepath, 'w') as f:
                json.dump(self.to_dict(), f, indent=2)
        except Exception as e:
            print(f"Error saving config to {filepath}: {e}")
