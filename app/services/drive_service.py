import logging
import os
from typing import Optional
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from google.oauth2.service_account import Credentials
from app.core.config import settings

class DriveService:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.service = None
        self._init_service()
    
    def _init_service(self):
        try:
            credentials = Credentials.from_service_account_file(
                settings.GOOGLE_APPLICATION_CREDENTIALS,
                scopes=['https://www.googleapis.com/auth/drive']
            )
            self.service = build('drive', 'v3', credentials=credentials)
            self.logger.info("Google Drive service initialized")
        except Exception as e:
            self.logger.error(f"Failed to initialize Google Drive service: {e}")
            raise
    
    async def upload_video(self, video_path: str, filename: Optional[str] = None) -> Optional[str]:
        """Upload video to Google Drive and return public URL"""
        if not self.service:
            raise Exception("Drive service not initialized")
        
        if not os.path.exists(video_path):
            raise Exception(f"Video file not found: {video_path}")
        
        try:
            if not filename:
                filename = os.path.basename(video_path)
            
            # File metadata
            file_metadata = {
                'name': filename,
                'parents': [settings.GOOGLE_DRIVE_FOLDER_ID]
            }
            
            # Upload file
            media = MediaFileUpload(
                video_path, 
                mimetype='video/mp4',
                resumable=True
            )
            
            self.logger.info(f"Uploading video to Drive: {filename}")
            
            file = self.service.files().create(
                body=file_metadata,
                media_body=media,
                fields='id,name,webViewLink,webContentLink'
            ).execute()
            
            file_id = file.get('id')
            
            # Make file publicly viewable
            await self._make_file_public(file_id)
            
            # Get public URL
            public_url = f"https://drive.google.com/uc?export=download&id={file_id}"
            
            self.logger.info(f"Video uploaded successfully: {public_url}")
            return public_url
            
        except Exception as e:
            self.logger.error(f"Failed to upload video to Drive: {e}")
            raise
    
    async def _make_file_public(self, file_id: str):
        """Make the uploaded file publicly accessible"""
        try:
            permission = {
                'type': 'anyone',
                'role': 'reader'
            }
            
            self.service.permissions().create(
                fileId=file_id,
                body=permission
            ).execute()
            
            self.logger.info(f"File made public: {file_id}")
            
        except Exception as e:
            self.logger.error(f"Failed to make file public: {e}")
            raise
    
    async def delete_file(self, file_id: str) -> bool:
        """Delete file from Google Drive"""
        try:
            self.service.files().delete(fileId=file_id).execute()
            self.logger.info(f"Deleted file from Drive: {file_id}")
            return True
        except Exception as e:
            self.logger.error(f"Failed to delete file: {e}")
            return False
    
    def get_file_id_from_url(self, url: str) -> Optional[str]:
        """Extract file ID from Google Drive URL"""
        import re
        
        patterns = [
            r'/file/d/([a-zA-Z0-9-_]+)',
            r'id=([a-zA-Z0-9-_]+)',
            r'/([a-zA-Z0-9-_]+)/view'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)
        
        return None
    
    async def cleanup_old_videos(self, max_files: int = 100):
        """Clean up old uploaded videos to manage storage"""
        try:
            # Get all video files in the folder
            results = self.service.files().list(
                q=f"parents in '{settings.GOOGLE_DRIVE_FOLDER_ID}' and mimeType contains 'video'",
                orderBy='createdTime asc',
                fields='files(id,name,createdTime)'
            ).execute()
            
            files = results.get('files', [])
            
            if len(files) > max_files:
                files_to_delete = files[:-max_files]  # Keep only the latest max_files
                
                for file in files_to_delete:
                    await self.delete_file(file['id'])
                    self.logger.info(f"Cleaned up old video: {file['name']}")
                
                self.logger.info(f"Cleaned up {len(files_to_delete)} old videos")
            
        except Exception as e:
            self.logger.error(f"Failed to cleanup old videos: {e}")
    
    async def get_folder_info(self) -> dict:
        """Get information about the Drive folder"""
        try:
            folder = self.service.files().get(
                fileId=settings.GOOGLE_DRIVE_FOLDER_ID,
                fields='id,name,createdTime,webViewLink'
            ).execute()
            
            # Get file count in folder
            results = self.service.files().list(
                q=f"parents in '{settings.GOOGLE_DRIVE_FOLDER_ID}'",
                fields='files(id)'
            ).execute()
            
            file_count = len(results.get('files', []))
            
            return {
                'folder_id': folder['id'],
                'folder_name': folder['name'],
                'created_time': folder['createdTime'],
                'web_view_link': folder['webViewLink'],
                'file_count': file_count
            }
            
        except Exception as e:
            self.logger.error(f"Failed to get folder info: {e}")
            return {}