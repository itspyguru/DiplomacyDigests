from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import logging
from contextlib import asynccontextmanager

from app.routers import telegram, instagram, health
from app.core.config import settings
from app.core.logging import setup_logging

@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging()
    logging.info("Starting Telegram to Instagram Video Processor")
    yield
    logging.info("Shutting down application")

app = FastAPI(
    title="Telegram to Instagram Video Processor",
    description="Automated video processing and posting service",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(telegram.router, prefix="/api/v1/telegram", tags=["telegram"])
app.include_router(instagram.router, prefix="/api/v1/instagram", tags=["instagram"])
app.include_router(health.router, prefix="/health", tags=["health"])

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=settings.PORT,
        reload=settings.DEBUG
    )