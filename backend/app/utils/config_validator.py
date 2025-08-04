import os
import logging
from typing import Dict, List, Tuple
from pathlib import Path
from app.core.config import settings

class ConfigValidator:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.required_env_vars = [
            'TELEGRAM_BOT_TOKEN',
            'INSTAGRAM_ACCESS_TOKEN', 
            'INSTAGRAM_USER_ID',
            'GOOGLE_APPLICATION_CREDENTIALS',
            'GOOGLE_DRIVE_FOLDER_ID',
            'GEMINI_API_KEY'
        ]
        self.optional_env_vars = [
            'TELEGRAM_WEBHOOK_SECRET',
            'DEBUG',
            'PORT',
            'TEMP_DIR',
            'BACKGROUNDS_DIR',
            'FFMPEG_PATH',
            'MAX_VIDEO_SIZE_MB',
            'MAX_VIDEO_DURATION_SECONDS'
        ]
    
    def validate_configuration(self) -> Tuple[bool, List[str]]:
        """Validate all configuration settings"""
        errors = []
        
        # Check required environment variables
        missing_vars = self._check_required_env_vars()
        if missing_vars:
            errors.extend([f"Missing required environment variable: {var}" for var in missing_vars])
        
        # Check file paths
        file_errors = self._check_file_paths()
        errors.extend(file_errors)
        
        # Check directory permissions
        dir_errors = self._check_directory_permissions()
        errors.extend(dir_errors)
        
        # Check service configurations
        service_errors = self._check_service_configurations()
        errors.extend(service_errors)
        
        is_valid = len(errors) == 0
        
        if is_valid:
            self.logger.info("Configuration validation passed")
        else:
            self.logger.error(f"Configuration validation failed: {errors}")
        
        return is_valid, errors
    
    def _check_required_env_vars(self) -> List[str]:
        """Check if all required environment variables are set"""
        missing = []
        
        for var in self.required_env_vars:
            value = os.getenv(var)
            if not value or value.strip() == "":
                missing.append(var)
        
        return missing
    
    def _check_file_paths(self) -> List[str]:
        """Check if required file paths exist"""
        errors = []
        
        # Check Google Application Credentials
        credentials_path = settings.GOOGLE_APPLICATION_CREDENTIALS
        if not os.path.exists(credentials_path):
            errors.append(f"Google credentials file not found: {credentials_path}")
        
        # Check if backgrounds directory exists
        backgrounds_dir = Path(settings.BACKGROUNDS_DIR)
        if not backgrounds_dir.exists():
            self.logger.warning(f"Backgrounds directory not found: {backgrounds_dir}")
            # Try to create it
            try:
                backgrounds_dir.mkdir(parents=True, exist_ok=True)
                self.logger.info(f"Created backgrounds directory: {backgrounds_dir}")
            except Exception as e:
                errors.append(f"Cannot create backgrounds directory: {e}")
        
        return errors
    
    def _check_directory_permissions(self) -> List[str]:
        """Check directory permissions for temp and backgrounds"""
        errors = []
        
        directories_to_check = [
            (settings.TEMP_DIR, "temp"),
            (settings.BACKGROUNDS_DIR, "backgrounds")
        ]
        
        for dir_path, dir_name in directories_to_check:
            try:
                path = Path(dir_path)
                path.mkdir(parents=True, exist_ok=True)
                
                # Test write permissions
                test_file = path / "test_permissions.tmp"
                test_file.write_text("test")
                test_file.unlink()
                
            except Exception as e:
                errors.append(f"Cannot write to {dir_name} directory {dir_path}: {e}")
        
        return errors
    
    def _check_service_configurations(self) -> List[str]:
        """Check service-specific configurations"""
        errors = []
        
        # Check Telegram bot token format
        if hasattr(settings, 'TELEGRAM_BOT_TOKEN'):
            token = settings.TELEGRAM_BOT_TOKEN
            if not token.count(':') == 1 or len(token.split(':')[0]) < 8:
                errors.append("Invalid Telegram bot token format")
        
        # Check Instagram user ID format (should be numeric)
        if hasattr(settings, 'INSTAGRAM_USER_ID'):
            user_id = settings.INSTAGRAM_USER_ID
            if not user_id.isdigit():
                errors.append("Instagram user ID should be numeric")
        
        # Check Gemini API key format
        if hasattr(settings, 'GEMINI_API_KEY'):
            api_key = settings.GEMINI_API_KEY
            if len(api_key) < 20:  # Basic length check
                errors.append("Gemini API key appears to be invalid")
        
        # Check numeric settings
        try:
            if settings.MAX_VIDEO_SIZE_MB <= 0:
                errors.append("MAX_VIDEO_SIZE_MB must be positive")
            if settings.MAX_VIDEO_DURATION_SECONDS <= 0:
                errors.append("MAX_VIDEO_DURATION_SECONDS must be positive")
            if settings.PORT <= 0 or settings.PORT > 65535:
                errors.append("PORT must be between 1 and 65535")
        except (AttributeError, TypeError) as e:
            errors.append(f"Invalid numeric configuration: {e}")
        
        return errors
    
    def get_configuration_summary(self) -> Dict[str, any]:
        """Get a summary of current configuration (safe for logging)"""
        summary = {
            'debug_mode': settings.DEBUG,
            'port': settings.PORT,
            'temp_dir': settings.TEMP_DIR,
            'backgrounds_dir': settings.BACKGROUNDS_DIR,
            'max_video_size_mb': settings.MAX_VIDEO_SIZE_MB,
            'max_video_duration_seconds': settings.MAX_VIDEO_DURATION_SECONDS,
            'ffmpeg_path': settings.FFMPEG_PATH,
            'has_telegram_token': bool(getattr(settings, 'TELEGRAM_BOT_TOKEN', None)),
            'has_instagram_token': bool(getattr(settings, 'INSTAGRAM_ACCESS_TOKEN', None)),
            'has_gemini_key': bool(getattr(settings, 'GEMINI_API_KEY', None)),
            'has_google_credentials': bool(getattr(settings, 'GOOGLE_APPLICATION_CREDENTIALS', None)),
            'has_drive_folder_id': bool(getattr(settings, 'GOOGLE_DRIVE_FOLDER_ID', None))
        }
        
        return summary

config_validator = ConfigValidator()