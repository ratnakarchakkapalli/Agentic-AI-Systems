"""Configuration management for the Data Analysis Agentic System"""

import os
from typing import Dict, Any
from pydantic_settings import BaseSettings
from pydantic import Field

class Config(BaseSettings):
    """Configuration class using Pydantic for validation"""
    
    # API Keys
    openai_api_key: str = Field(default="demo-mode-key", env="OPENAI_API_KEY")
    serper_api_key: str = Field(default="", env="SERPER_API_KEY")
    anthropic_api_key: str = Field(default="", env="ANTHROPIC_API_KEY")
    groq_api_key: str = Field(default="", env="GROQ_API_KEY")
    
    # System Settings
    debug: bool = Field(default=False, env="DEBUG")
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    max_iterations: int = Field(default=5, env="MAX_ITERATIONS")
    memory_backend: str = Field(default="local", env="MEMORY_BACKEND")
    
    # Model Configuration
    default_llm: str = Field(default="gpt-4-turbo-preview")
    temperature: float = Field(default=0.1)
    max_tokens: int = Field(default=4096)
    
    # Paths
    data_dir: str = Field(default="data")
    output_dir: str = Field(default="outputs")
    logs_dir: str = Field(default="logs")
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._ensure_directories()
    
    def _ensure_directories(self):
        """Ensure required directories exist"""
        for dir_path in [self.data_dir, self.output_dir, self.logs_dir]:
            os.makedirs(dir_path, exist_ok=True)
    
    @property
    def is_demo_mode(self) -> bool:
        """Check if running in demo mode (without real API keys)"""
        return (self.openai_api_key == "demo-mode-key" or 
                self.openai_api_key.startswith("sk-your_actual") or
                self.openai_api_key == "your_openai_api_key_here")
    
    def get_llm_config(self) -> Dict[str, Any]:
        """Get LLM configuration"""
        return {
            "model": self.default_llm,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
            "api_key": self.openai_api_key,
            "demo_mode": self.is_demo_mode
        }
