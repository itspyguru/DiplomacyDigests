import logging
import traceback
from typing import Optional, Dict, Any
from app.services.telegram_service import TelegramService

class ErrorHandler:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.telegram_service = TelegramService()
    
    async def handle_processing_error(
        self, 
        error: Exception, 
        context: Dict[str, Any], 
        chat_id: Optional[int] = None
    ):
        """Handle processing errors with logging and user notification"""
        
        error_info = {
            'error_type': type(error).__name__,
            'error_message': str(error),
            'context': context,
            'traceback': traceback.format_exc()
        }
        
        # Log the error
        self.logger.error(f"Processing error: {error_info}")
        
        # Notify user if chat_id is provided
        if chat_id:
            user_message = self._get_user_friendly_message(error)
            await self.telegram_service.send_message(chat_id, user_message)
        
        return error_info
    
    def _get_user_friendly_message(self, error: Exception) -> str:
        """Convert technical errors to user-friendly messages"""
        error_type = type(error).__name__
        error_message = str(error).lower()
        
        # Video validation errors
        if 'video too large' in error_message:
            return "❌ Video file is too large. Please send a smaller video (max 100MB)."
        
        if 'video too long' in error_message:
            return "❌ Video is too long. Please send a video under 60 seconds."
        
        if 'unsupported format' in error_message:
            return "❌ Unsupported video format. Please send an MP4 video."
        
        # Processing errors
        if 'ffmpeg' in error_message:
            return "❌ Video processing failed. Please try with a different video."
        
        if 'background' in error_message:
            return "❌ Background processing failed. Please try again in a few minutes."
        
        # Service errors
        if 'instagram' in error_message:
            return "❌ Failed to post to Instagram. Please check your Instagram connection and try again."
        
        if 'drive' in error_message or 'upload' in error_message:
            return "❌ Failed to upload video. Please check your storage settings and try again."
        
        if 'hashtag' in error_message or 'gemini' in error_message:
            return "❌ AI processing failed. Your video will be posted without generated hashtags."
        
        # Network errors
        if 'timeout' in error_message or 'connection' in error_message:
            return "❌ Network error. Please check your connection and try again."
        
        # Generic errors
        return "❌ Something went wrong processing your video. Please try again or contact support."
    
    async def log_performance_metrics(self, metrics: Dict[str, Any]):
        """Log performance metrics for monitoring"""
        self.logger.info(f"Performance metrics: {metrics}")
    
    async def log_user_activity(self, chat_id: int, action: str, metadata: Dict[str, Any] = None):
        """Log user activity for analytics"""
        activity_info = {
            'chat_id': chat_id,
            'action': action,
            'metadata': metadata or {}
        }
        self.logger.info(f"User activity: {activity_info}")

error_handler = ErrorHandler()