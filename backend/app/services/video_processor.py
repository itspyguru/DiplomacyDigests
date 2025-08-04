import os
import asyncio
import logging
import tempfile
import time
from pathlib import Path
from typing import Optional
from app.models.telegram import VideoProcessRequest
from app.services.telegram_service import TelegramService
from app.services.background_service import BackgroundService
from app.services.ffmpeg_service import FFmpegService
from app.services.gemini_service import GeminiService
from app.services.drive_service import DriveService
from app.services.instagram_service import InstagramService
from app.utils.error_handler import error_handler
from app.utils.monitoring import performance_monitor
from app.utils.exceptions import *
from app.core.config import settings

class VideoProcessor:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.telegram_service = TelegramService()
        self.background_service = BackgroundService()
        self.ffmpeg_service = FFmpegService()
        self.gemini_service = GeminiService()
        self.drive_service = DriveService()
        self.instagram_service = InstagramService()
        
        # Ensure temp directory exists
        Path(settings.TEMP_DIR).mkdir(parents=True, exist_ok=True)
    
    async def process_and_post(self, request: VideoProcessRequest):
        """Main processing pipeline with error handling and monitoring"""
        temp_files = []
        pipeline_start = time.time()
        steps_timing = {}
        
        try:
            # Log user activity
            await error_handler.log_user_activity(
                request.chat_id, 
                "process_video_start", 
                {"message_id": request.message_id}
            )
            
            async with performance_monitor.monitor_processing_time("video_processing_pipeline"):
                self.logger.info(f"Starting video processing for chat {request.chat_id}")
                
                # Step 1: Download video from Telegram
                step_start = time.time()
                input_video_path = await self._download_video(request.video_url)
                temp_files.append(input_video_path)
                steps_timing["download_video"] = time.time() - step_start
                
                # Step 2: Validate video
                step_start = time.time()
                is_valid, validation_message = self.ffmpeg_service.validate_video_file(input_video_path)
                if not is_valid:
                    raise VideoValidationException(f"Video validation failed: {validation_message}")
                steps_timing["validate_video"] = time.time() - step_start
                
                # Step 3: Get next background image
                step_start = time.time()
                background_path = await self.background_service.get_next_background()
                steps_timing["get_background"] = time.time() - step_start
                
                # Step 4: Download background if needed
                step_start = time.time()
                if not await self.background_service.download_background(background_path):
                    raise DriveServiceException(f"Failed to download background: {background_path}")
                steps_timing["download_background"] = time.time() - step_start
            
                # Step 5: Process video with FFmpeg
                step_start = time.time()
                output_video_path = await self._process_video(input_video_path, background_path)
                temp_files.append(output_video_path)
                steps_timing["process_video"] = time.time() - step_start
                
                # Step 6: Upload processed video to Google Drive
                step_start = time.time()
                public_video_url = await self.drive_service.upload_video(
                    output_video_path, 
                    f"processed_video_{request.chat_id}_{request.message_id}.mp4"
                )
                steps_timing["upload_video"] = time.time() - step_start
                
                # Step 7: Generate hashtags and enhance caption (parallel)
                step_start = time.time()
                try:
                    hashtags_task = asyncio.create_task(
                        self.gemini_service.generate_hashtags(request.caption)
                    )
                    caption_task = asyncio.create_task(
                        self.gemini_service.enhance_caption(request.caption)
                    )
                    
                    hashtags, enhanced_caption = await asyncio.gather(
                        hashtags_task, caption_task, return_exceptions=True
                    )
                    
                    # Handle Gemini service failures gracefully
                    if isinstance(hashtags, Exception):
                        self.logger.warning(f"Hashtag generation failed: {hashtags}")
                        hashtags = []
                    
                    if isinstance(enhanced_caption, Exception):
                        self.logger.warning(f"Caption enhancement failed: {enhanced_caption}")
                        enhanced_caption = request.caption
                        
                except Exception as e:
                    self.logger.warning(f"AI processing failed, using fallback: {e}")
                    hashtags = []
                    enhanced_caption = request.caption
                
                steps_timing["ai_processing"] = time.time() - step_start
                
                # Step 8: Combine caption with hashtags
                final_caption = self._format_final_caption(enhanced_caption, hashtags)
                
                # Step 9: Post to Instagram
                step_start = time.time()
                instagram_post_id = await self.instagram_service.create_and_publish_media(
                    public_video_url, 
                    final_caption
                )
                steps_timing["instagram_post"] = time.time() - step_start
                
                # Log pipeline metrics
                file_sizes = {
                    "input_video_mb": os.path.getsize(input_video_path) / 1024 / 1024,
                    "output_video_mb": os.path.getsize(output_video_path) / 1024 / 1024
                }
                
                await performance_monitor.log_processing_pipeline_metrics(
                    pipeline_start, steps_timing, file_sizes
                )
                
                # Step 10: Clean up temporary files
                await self._cleanup_temp_files(temp_files)
                
                # Step 11: Optional cleanup of old Drive files
                asyncio.create_task(self.drive_service.cleanup_old_videos())
                
                # Log successful completion
                await error_handler.log_user_activity(
                    request.chat_id, 
                    "process_video_success", 
                    {"instagram_post_id": instagram_post_id, "processing_time": time.time() - pipeline_start}
                )
                
                self.logger.info(f"Video processing completed successfully. Instagram post: {instagram_post_id}")
            
        except Exception as e:
            # Handle errors with proper context
            context = {
                "chat_id": request.chat_id,
                "message_id": request.message_id,
                "video_url": request.video_url[:50] + "..." if len(request.video_url) > 50 else request.video_url,
                "processing_time": time.time() - pipeline_start,
                "completed_steps": list(steps_timing.keys())
            }
            
            await error_handler.handle_processing_error(e, context, request.chat_id)
            await self._cleanup_temp_files(temp_files)
            raise
    
    async def _download_video(self, video_url: str) -> str:
        """Download video from Telegram"""
        temp_dir = Path(settings.TEMP_DIR)
        video_filename = f"input_video_{asyncio.current_task().get_name()}_{os.getpid()}.mp4"
        video_path = temp_dir / video_filename
        
        success = await self.telegram_service.download_file(str(video_url), str(video_path))
        
        if not success or not video_path.exists():
            raise Exception("Failed to download video from Telegram")
        
        self.logger.info(f"Downloaded video: {video_path}")
        return str(video_path)
    
    async def _process_video(self, input_video_path: str, background_path: str) -> str:
        """Process video with background overlay"""
        temp_dir = Path(settings.TEMP_DIR)
        output_filename = f"output_video_{asyncio.current_task().get_name()}_{os.getpid()}.mp4"
        output_path = temp_dir / output_filename
        
        success = await self.ffmpeg_service.overlay_video_on_background(
            background_path,
            input_video_path,
            str(output_path)
        )
        
        if not success or not output_path.exists():
            raise Exception("FFmpeg processing failed")
        
        self.logger.info(f"Processed video: {output_path}")
        return str(output_path)
    
    def _format_final_caption(self, caption: str, hashtags: list) -> str:
        """Format the final caption with hashtags"""
        # Limit caption length (Instagram has limits)
        max_caption_length = 2200 - len(' '.join(hashtags)) - 10  # Leave some buffer
        
        if len(caption) > max_caption_length:
            caption = caption[:max_caption_length-3] + "..."
        
        # Add hashtags
        hashtags_str = ' '.join(hashtags)
        final_caption = f"{caption}\n\n{hashtags_str}"
        
        return final_caption
    
    async def _cleanup_temp_files(self, file_paths: list):
        """Clean up temporary files"""
        for file_path in file_paths:
            try:
                if os.path.exists(file_path):
                    os.remove(file_path)
                    self.logger.info(f"Cleaned up temp file: {file_path}")
            except Exception as e:
                self.logger.warning(f"Failed to cleanup {file_path}: {e}")
    
    async def get_processing_status(self) -> dict:
        """Get status of video processing capabilities"""
        status = {
            "ffmpeg_available": False,
            "backgrounds_available": False,
            "drive_service_ready": False,
            "instagram_service_ready": False,
            "gemini_service_ready": False
        }
        
        try:
            # Check FFmpeg
            is_valid, _ = self.ffmpeg_service.validate_video_file("/dev/null")
            status["ffmpeg_available"] = True  # If validation runs without error
        except:
            pass
        
        try:
            # Check backgrounds
            backgrounds_dir = Path(settings.BACKGROUNDS_DIR)
            background_files = list(backgrounds_dir.glob("bg*.jpg"))
            status["backgrounds_available"] = len(background_files) >= 3
        except:
            pass
        
        try:
            # Check Drive service
            folder_info = await self.drive_service.get_folder_info()
            status["drive_service_ready"] = bool(folder_info)
        except:
            pass
        
        try:
            # Check Instagram service
            status["instagram_service_ready"] = self.instagram_service.validate_access_token()
        except:
            pass
        
        try:
            # Check Gemini service (try to generate a simple hashtag)
            test_hashtags = await self.gemini_service.generate_hashtags("test", max_hashtags=1)
            status["gemini_service_ready"] = len(test_hashtags) > 0
        except:
            pass
        
        return status