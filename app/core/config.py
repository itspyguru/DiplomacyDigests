from pydantic_settings import BaseSettings
from typing import Optional
import os

class Settings(BaseSettings):
    # Application
    DEBUG: bool = False
    PORT: int = 8000
    
    # Telegram
    TELEGRAM_BOT_TOKEN: str
    TELEGRAM_WEBHOOK_SECRET: Optional[str] = None
    
    # Instagram
    INSTAGRAM_ACCESS_TOKEN: str
    INSTAGRAM_USER_ID: str
    
    # Google Cloud
    GOOGLE_APPLICATION_CREDENTIALS: str
    GOOGLE_DRIVE_FOLDER_ID: str
    
    # Gemini AI
    GEMINI_API_KEY: str
    
    # Storage
    TEMP_DIR: str = "/tmp/video_processor"
    BACKGROUNDS_DIR: str = "backgrounds"
    
    # FFmpeg
    FFMPEG_PATH: str = "ffmpeg"
    
    # Processing
    MAX_VIDEO_SIZE_MB: int = 100
    MAX_VIDEO_DURATION_SECONDS: int = 60
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()