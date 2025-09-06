"""
Standalone configuration settings for the ANPR system
This version can work without external dependencies like PostgreSQL and Redis
"""

from typing import List, Optional, Union
from pydantic import AnyHttpUrl, BaseSettings, validator
import os
from pathlib import Path


class StandaloneSettings(BaseSettings):
    # Project settings
    PROJECT_NAME: str = "ANPR System"
    VERSION: str = "1.0.0"
    ENVIRONMENT: str = "development"
    API_V1_STR: str = "/api/v1"
    
    # Security
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 8  # 8 days
    
    # Database - Use SQLite for standalone mode
    DATABASE_URL: str = "sqlite:///./anpr.db"
    USE_SQLITE: bool = True
    
    # Redis - Disable for standalone mode
    REDIS_URL: str = "redis://localhost:6379"
    USE_REDIS: bool = False
    
    # CORS
    BACKEND_CORS_ORIGINS: List[AnyHttpUrl] = [
        "http://localhost:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:3001",
    ]
    
    @validator("BACKEND_CORS_ORIGINS", pre=True)
    def assemble_cors_origins(cls, v: Union[str, List[str]]) -> Union[List[str], str]:
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",")]
        elif isinstance(v, (list, str)):
            return v
        raise ValueError(v)
    
    # Allowed hosts
    ALLOWED_HOSTS: List[str] = ["localhost", "127.0.0.1", "0.0.0.0"]
    
    # File upload settings
    UPLOAD_DIR: str = "./uploads"
    MAX_FILE_SIZE: int = 50 * 1024 * 1024  # 50MB
    ALLOWED_EXTENSIONS: List[str] = [".jpg", ".jpeg", ".png", ".bmp", ".tiff", ".mp4", ".avi", ".mov"]
    
    # AI Model settings
    MODEL_PATH: str = "./ai-models"
    YOLO_MODEL_PATH: str = "./ai-models/yolo_license_plate.pt"
    OCR_LANGUAGES: List[str] = ["en"]
    CONFIDENCE_THRESHOLD: float = 0.5
    
    # Processing settings
    MAX_WORKERS: int = 4
    BATCH_SIZE: int = 10
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "./logs/anpr.log"
    
    # WebSocket settings
    WS_HEARTBEAT_INTERVAL: int = 30
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Create settings instance
standalone_settings = StandaloneSettings()

# Ensure directories exist
Path(standalone_settings.UPLOAD_DIR).mkdir(parents=True, exist_ok=True)
Path(standalone_settings.MODEL_PATH).mkdir(parents=True, exist_ok=True)
Path("./logs").mkdir(parents=True, exist_ok=True)
