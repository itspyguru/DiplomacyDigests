from fastapi import APIRouter, HTTPException, BackgroundTasks, Depends
from fastapi.security import HTTPBearer
import logging
from app.models.telegram import TelegramUpdate, VideoProcessRequest
from app.services.telegram_service import TelegramService
from app.services.video_processor import VideoProcessor
from app.core.config import settings

router = APIRouter()
security = HTTPBearer() if settings.TELEGRAM_WEBHOOK_SECRET else None
logger = logging.getLogger(__name__)

telegram_service = TelegramService()
video_processor = VideoProcessor()

@router.post("/webhook")
async def telegram_webhook(
    update: TelegramUpdate, 
    background_tasks: BackgroundTasks,
    token = Depends(security) if security else None
):
    if settings.TELEGRAM_WEBHOOK_SECRET and token:
        if token.credentials != settings.TELEGRAM_WEBHOOK_SECRET:
            raise HTTPException(status_code=401, detail="Invalid webhook secret")
    
    logger.info(f"Received Telegram update: {update.update_id}")
    
    if not update.message or not update.message.video:
        logger.warning("Update does not contain video message")
        return {"status": "ignored", "reason": "no_video"}
    
    message = update.message
    video = message.video
    caption = message.caption or ""
    
    # Validate video constraints
    if video.file_size and video.file_size > settings.MAX_VIDEO_SIZE_MB * 1024 * 1024:
        await telegram_service.send_message(
            message.chat.id, 
            f"Video too large. Max size: {settings.MAX_VIDEO_SIZE_MB}MB"
        )
        return {"status": "error", "reason": "video_too_large"}
    
    if video.duration > settings.MAX_VIDEO_DURATION_SECONDS:
        await telegram_service.send_message(
            message.chat.id, 
            f"Video too long. Max duration: {settings.MAX_VIDEO_DURATION_SECONDS}s"
        )
        return {"status": "error", "reason": "video_too_long"}
    
    # Get video file URL
    try:
        video_url = await telegram_service.get_file_url(video.file_id)
        
        background_tasks.add_task(
            process_video_task,
            video_url,
            caption,
            message.chat.id,
            message.message_id
        )
        
        await telegram_service.send_message(
            message.chat.id, 
            "🎬 Processing your video... I'll post it to Instagram shortly!"
        )
        
        return {"status": "processing"}
        
    except Exception as e:
        logger.error(f"Error processing video: {e}")
        await telegram_service.send_message(
            message.chat.id, 
            "❌ Error processing video. Please try again."
        )
        return {"status": "error", "reason": str(e)}

async def process_video_task(video_url: str, caption: str, chat_id: int, message_id: int):
    try:
        await video_processor.process_and_post(
            VideoProcessRequest(
                video_url=video_url,
                caption=caption,
                chat_id=chat_id,
                message_id=message_id
            )
        )
        
        await telegram_service.send_message(
            chat_id, 
            "✅ Video posted to Instagram successfully!"
        )
        
    except Exception as e:
        logger.error(f"Background task error: {e}")
        await telegram_service.send_message(
            chat_id, 
            f"❌ Failed to post video: {str(e)}"
        )