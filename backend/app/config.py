import os
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    # API Configurations
    GEMINI_API_KEY: str | None = None
    
    # Storage Configurations
    BASE_DIR: Path = Path(__file__).resolve().parent.parent.parent
    UPLOAD_DIR: Path = BASE_DIR / "data"
    
    # NLP Configuration
    SPACY_MODEL: str = "en_core_web_sm"
    
    # App Metadata
    APP_NAME: str = "Smart Document Parser & Resume Screener"
    DEBUG: bool = False
    
    model_config = SettingsConfigDict(env_file=os.path.join(BASE_DIR, ".env"), extra="ignore")

settings = Settings()

# Ensure upload directory exists
settings.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
