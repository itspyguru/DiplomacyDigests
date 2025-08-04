import asyncio
import logging
import ffmpeg
import os
from pathlib import Path
from typing import Tuple
from app.core.config import settings

class FFmpegService:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    async def overlay_video_on_background(
        self, 
        background_path: str, 
        video_path: str, 
        output_path: str
    ) -> bool:
        try:
            self.logger.info(f"Processing video overlay: {video_path} on {background_path}")
            
            # Create output directory if it doesn't exist
            Path(output_path).parent.mkdir(parents=True, exist_ok=True)
            
            # Build FFmpeg command using ffmpeg-python
            background = ffmpeg.input(background_path)
            video = ffmpeg.input(video_path)
            
            # Scale video to 720x720 (maintaining aspect ratio)
            scaled_video = ffmpeg.filter(video['v'], 'scale', 720, 720)
            
            # Overlay video on background (centered)
            overlaid = ffmpeg.overlay(
                background, 
                scaled_video, 
                x='(W-w)/2', 
                y='(H-h)/2'
            )
            
            # Output with audio from original video
            output = ffmpeg.output(
                overlaid, 
                video['a'], 
                output_path,
                vcodec='libx264',
                acodec='copy',
                **{'preset': 'fast', 'crf': '23'}
            )
            
            # Run the command
            await self._run_ffmpeg_async(output)
            
            if os.path.exists(output_path):
                self.logger.info(f"Video processing completed: {output_path}")
                return True
            else:
                self.logger.error("Output file was not created")
                return False
                
        except Exception as e:
            self.logger.error(f"FFmpeg processing failed: {e}")
            return False
    
    async def _run_ffmpeg_async(self, ffmpeg_output):
        """Run FFmpeg command asynchronously"""
        loop = asyncio.get_event_loop()
        
        def run_ffmpeg():
            try:
                ffmpeg.run(ffmpeg_output, overwrite_output=True, quiet=True)
            except ffmpeg.Error as e:
                error_message = e.stderr.decode('utf-8') if e.stderr else str(e)
                raise Exception(f"FFmpeg error: {error_message}")
        
        await loop.run_in_executor(None, run_ffmpeg)
    
    async def get_video_info(self, video_path: str) -> dict:
        """Get video information using ffprobe"""
        try:
            probe = ffmpeg.probe(video_path)
            video_stream = next((stream for stream in probe['streams'] 
                               if stream['codec_type'] == 'video'), None)
            audio_stream = next((stream for stream in probe['streams'] 
                               if stream['codec_type'] == 'audio'), None)
            
            info = {
                'duration': float(probe['format']['duration']),
                'size': int(probe['format']['size']),
                'format': probe['format']['format_name']
            }
            
            if video_stream:
                info.update({
                    'width': int(video_stream['width']),
                    'height': int(video_stream['height']),
                    'fps': eval(video_stream['r_frame_rate']),
                    'video_codec': video_stream['codec_name']
                })
            
            if audio_stream:
                info.update({
                    'audio_codec': audio_stream['codec_name'],
                    'sample_rate': int(audio_stream['sample_rate'])
                })
            
            return info
            
        except Exception as e:
            self.logger.error(f"Failed to get video info: {e}")
            return {}
    
    def validate_video_file(self, video_path: str) -> Tuple[bool, str]:
        """Validate video file format and constraints"""
        if not os.path.exists(video_path):
            return False, "Video file does not exist"
        
        try:
            info = asyncio.run(self.get_video_info(video_path))
            
            if not info:
                return False, "Unable to read video information"
            
            # Check duration
            if info.get('duration', 0) > settings.MAX_VIDEO_DURATION_SECONDS:
                return False, f"Video too long: {info['duration']}s (max: {settings.MAX_VIDEO_DURATION_SECONDS}s)"
            
            # Check file size
            file_size_mb = info.get('size', 0) / (1024 * 1024)
            if file_size_mb > settings.MAX_VIDEO_SIZE_MB:
                return False, f"Video too large: {file_size_mb:.1f}MB (max: {settings.MAX_VIDEO_SIZE_MB}MB)"
            
            # Check format
            supported_formats = ['mov,mp4,m4a,3gp,3g2,mj2', 'mp4', 'avi', 'mkv']
            if info.get('format') not in supported_formats:
                return False, f"Unsupported format: {info.get('format')}"
            
            return True, "Valid video file"
            
        except Exception as e:
            return False, f"Video validation error: {str(e)}"