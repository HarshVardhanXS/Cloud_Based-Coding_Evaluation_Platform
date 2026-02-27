import os
import secrets
from typing import Optional, List
from pydantic_settings import BaseSettings
from pydantic import validator


class Settings(BaseSettings):
    """Application settings"""
    
    # Application
    APP_NAME: str = "Cloud Code Platform"
    DEBUG: bool = False
    API_V1_STR: str = "/api/v1"
    
    # Database - Use async PostgreSQL for production
    DATABASE_URL: str = "postgresql+psycopg2://postgres:postgres@localhost:5432/cloud_code_platform"
    ASYNC_DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/cloud_code_platform"
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # Authentication - Generate secure secret key if not provided
    SECRET_KEY: str = secrets.token_urlsafe(32)
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Code execution - Reduced limits for security
    EXECUTION_TIMEOUT: int = 3000  # 3 seconds (reduced from 5)
    EXECUTION_MEMORY_LIMIT: str = "64m"  # Reduced from 256m
    EXECUTION_CPU_LIMIT: float = 0.5  # Reduced from 1.0
    
    # Test cases directory
    TEST_CASES_DIR: str = "./test_cases"
    
    # CORS - More restrictive in production
    BACKEND_CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:8000"]
    
    # Security settings
    MAX_REQUEST_SIZE: int = 10 * 1024 * 1024  # 10MB max request size
    RATE_LIMIT_REQUESTS: int = 100  # Requests per minute
    RATE_LIMIT_WINDOW: int = 60  # Time window in seconds
    
    # Worker settings
    WORKER_CONCURRENCY: int = 4
    WORKER_MAX_TASKS_PER_CHILD: int = 100
    WORKER_PREFETCH_MULTIPLIER: int = 1
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    @validator("SECRET_KEY", pre=True, always=True)
    def validate_secret_key(cls, v):
        """Ensure secret key is secure"""
        if v == "your-secret-key-change-in-production" or len(v) < 32:
            raise ValueError("SECRET_KEY must be at least 32 characters long and not the default value")
        return v
    
    @validator("BACKEND_CORS_ORIGINS", pre=True)
    def assemble_cors_origins(cls, v):
        """Assemble CORS origins from string or list"""
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",")]
        elif isinstance(v, (list, str)):
            return v
        raise ValueError("Invalid CORS origins format")
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


# Create settings instance
settings = Settings()

# Ensure test cases directory exists
os.makedirs(settings.TEST_CASES_DIR, exist_ok=True)
