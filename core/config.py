from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    # Application
    APP_NAME: str = "AI Job Screening System"
    DEBUG: bool = True
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    # Database
    DATABASE_URL: str = "sqlite:///./screening_ai.db"
    
    # OpenRouter API - MUST be set in .env file
    OPENROUTER_API_KEY: str
    OPENROUTER_BASE_URL: str = "https://openrouter.ai/api/v1"
    
    # AI Models
    DEFAULT_MODEL: str = "tngtech/deepseek-r1t2-chimera:free"
    FALLBACK_MODELS: List[str] = ["tngtech/deepseek-r1t-chimera:free", "google/gemini-2.0-flash-exp:free"]
    
    # Storage
    UPLOAD_DIRECTORY: str = "./storage/uploads"
    TEMP_DIRECTORY: str = "./storage/temp"
    MAX_FILE_SIZE: int = 10 * 1024 * 1024  # 10MB

    class Config:
        env_file = ".env"

settings = Settings()