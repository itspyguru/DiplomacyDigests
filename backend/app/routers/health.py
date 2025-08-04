from fastapi import APIRouter, HTTPException
import subprocess
import os
from app.core.config import settings

router = APIRouter()

@router.get("/")
async def health_check():
    return {
        "status": "healthy",
        "service": "telegram-instagram-processor",
        "version": "1.0.0"
    }

@router.get("/readiness")
async def readiness_check():
    checks = {}
    
    # Check FFmpeg
    try:
        result = subprocess.run([settings.FFMPEG_PATH, "-version"], 
                              capture_output=True, text=True, timeout=5)
        checks["ffmpeg"] = result.returncode == 0
    except Exception:
        checks["ffmpeg"] = False
    
    # Check temp directory
    checks["temp_dir"] = os.path.exists(settings.TEMP_DIR)
    
    # Check backgrounds directory
    checks["backgrounds_dir"] = os.path.exists(settings.BACKGROUNDS_DIR)
    
    all_healthy = all(checks.values())
    
    return {
        "status": "ready" if all_healthy else "not_ready",
        "checks": checks
    }