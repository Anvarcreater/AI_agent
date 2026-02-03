"""
Configuration management using Pydantic Settings.
"""
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import field_validator
from typing import List, Union
import os


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Application
    app_name: str = "AI Testing Agent"
    app_version: str = "1.0.0"
    base_url: str = "http://localhost:8000"
    debug: bool = True
    
    # Database
    database_url: str = "sqlite+aiosqlite:///./data/ai_testing_agent.db"
    
    # Security
    secret_key: str = "dev-secret-key-change-in-production"
    encryption_key: str = "dev-encryption-key-change-in-production"
    
    # File Storage
    upload_dir: str = "./data/uploads"
    export_dir: str = "./data/exports"
    max_upload_size: int = 10485760  # 10MB
    
    # Vector Database
    chroma_db_path: str = "./data/chroma_db"
    
    # Model Defaults
    default_model_provider: str = "openai"
    default_model_name: str = "gpt-4o"
    default_temperature: float = 0.7
    default_max_tokens: int = 8000
    
    # RAG Settings
    rag_enabled: bool = True
    chunk_size: int = 1000
    chunk_overlap: int = 200
    top_k_results: int = 5
    
    # CORS - can be comma-separated string or list
    allowed_origins: Union[str, List[str]] = "http://localhost:8501,http://localhost:3000"
    
    @field_validator('allowed_origins', mode='before')
    @classmethod
    def parse_allowed_origins(cls, v):
        """Parse allowed_origins from string or list."""
        if isinstance(v, str):
            # Split by comma and strip whitespace
            return [origin.strip() for origin in v.split(',') if origin.strip()]
        return v
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False
    )
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Ensure directories exist
        os.makedirs(self.upload_dir, exist_ok=True)
        os.makedirs(self.export_dir, exist_ok=True)
        os.makedirs(self.chroma_db_path, exist_ok=True)
        os.makedirs(os.path.dirname(self.database_url.replace("sqlite+aiosqlite:///", "")), exist_ok=True)


# Global settings instance
settings = Settings()
