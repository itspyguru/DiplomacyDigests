class VideoProcessorException(Exception):
    """Base exception for video processor"""
    pass

class TelegramServiceException(VideoProcessorException):
    """Telegram service related exceptions"""
    pass

class FFmpegProcessingException(VideoProcessorException):
    """FFmpeg processing related exceptions"""
    pass

class InstagramServiceException(VideoProcessorException):
    """Instagram service related exceptions"""
    pass

class DriveServiceException(VideoProcessorException):
    """Google Drive service related exceptions"""
    pass

class GeminiServiceException(VideoProcessorException):
    """Gemini AI service related exceptions"""
    pass

class VideoValidationException(VideoProcessorException):
    """Video validation related exceptions"""
    pass

class ConfigurationException(VideoProcessorException):
    """Configuration related exceptions"""
    pass