from pydantic_settings import BaseSettings
from typing import List
import os

class Settings(BaseSettings):
    # Database
    POSTGRES_URL: str = "postgresql://fra_user:fra_password@localhost:5432/fra_atlas"
    MONGODB_URL: str = "mongodb://localhost:27017/fra_atlas"
    
    # Security
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # CORS
    ALLOWED_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:8080", "http://127.0.0.1:5500"]
    
    # External APIs
    SATELLITE_API_KEY: str = ""
    GOOGLE_MAPS_API_KEY: str = ""
    
    # File Storage
    UPLOAD_DIR: str = "uploads"
    MAX_FILE_SIZE: int = 10 * 1024 * 1024  # 10MB
    
    # AI/ML
    MODEL_PATH: str = "models"
    BATCH_SIZE: int = 32
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379"
    
    class Config:
        env_file = ".env"

settings = Settings()