import json
import logging
import aiofiles
import httpx
from typing import List
from pathlib import Path
from googleapiclient.discovery import build
from google.oauth2.service_account import Credentials
from app.core.config import settings

class BackgroundService:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.backgrounds = [
            "bg1.jpg",
            "bg2.jpg", 
            "bg3.jpg"
        ]
        self.state_file = "background_state.json"
        self.drive_service = None
        self._init_drive_service()
    
    def _init_drive_service(self):
        try:
            credentials = Credentials.from_service_account_file(
                settings.GOOGLE_APPLICATION_CREDENTIALS,
                scopes=['https://www.googleapis.com/auth/drive']
            )
            self.drive_service = build('drive', 'v3', credentials=credentials)
            self.logger.info("Google Drive service initialized")
        except Exception as e:
            self.logger.error(f"Failed to initialize Google Drive service: {e}")
    
    async def get_next_background(self) -> str:
        current_index = await self._get_current_index()
        next_index = (current_index + 1) % len(self.backgrounds)
        
        await self._save_current_index(next_index)
        
        background_filename = self.backgrounds[next_index]
        background_path = Path(settings.BACKGROUNDS_DIR) / background_filename
        
        self.logger.info(f"Using background: {background_filename}")
        return str(background_path)
    
    async def _get_current_index(self) -> int:
        try:
            # Try to read from local state file first
            if Path(self.state_file).exists():
                async with aiofiles.open(self.state_file, 'r') as f:
                    content = await f.read()
                    data = json.loads(content)
                    return data.get('current_index', 0)
            
            # If no local file, try to read from Google Drive
            if self.drive_service:
                return await self._get_index_from_drive()
                
        except Exception as e:
            self.logger.warning(f"Failed to get current index: {e}")
        
        return 0  # Default to first background
    
    async def _save_current_index(self, index: int):
        data = {'current_index': index}
        
        try:
            # Save to local file
            async with aiofiles.open(self.state_file, 'w') as f:
                await f.write(json.dumps(data))
            
            # Save to Google Drive
            if self.drive_service:
                await self._save_index_to_drive(index)
                
        except Exception as e:
            self.logger.error(f"Failed to save current index: {e}")
    
    async def _get_index_from_drive(self) -> int:
        try:
            # Search for existing state file
            results = self.drive_service.files().list(
                q=f"name='{self.state_file}' and parents in '{settings.GOOGLE_DRIVE_FOLDER_ID}'",
                spaces='drive'
            ).execute()
            
            files = results.get('files', [])
            
            if files:
                file_id = files[0]['id']
                content = self.drive_service.files().get_media(fileId=file_id).execute()
                data = json.loads(content.decode('utf-8'))
                return data.get('current_index', 0)
                
        except Exception as e:
            self.logger.error(f"Failed to get index from Drive: {e}")
        
        return 0
    
    async def _save_index_to_drive(self, index: int):
        try:
            data = {'current_index': index}
            content = json.dumps(data)
            
            # Check if file exists
            results = self.drive_service.files().list(
                q=f"name='{self.state_file}' and parents in '{settings.GOOGLE_DRIVE_FOLDER_ID}'",
                spaces='drive'
            ).execute()
            
            files = results.get('files', [])
            
            from googleapiclient.http import MediaIoBaseUpload
            import io
            
            media = MediaIoBaseUpload(
                io.BytesIO(content.encode('utf-8')),
                mimetype='application/json'
            )
            
            if files:
                # Update existing file
                file_id = files[0]['id']
                self.drive_service.files().update(
                    fileId=file_id,
                    media_body=media
                ).execute()
            else:
                # Create new file
                file_metadata = {
                    'name': self.state_file,
                    'parents': [settings.GOOGLE_DRIVE_FOLDER_ID]
                }
                self.drive_service.files().create(
                    body=file_metadata,
                    media_body=media
                ).execute()
                
            self.logger.info(f"Saved background index {index} to Google Drive")
            
        except Exception as e:
            self.logger.error(f"Failed to save index to Drive: {e}")
    
    async def download_background(self, background_path: str) -> bool:
        if Path(background_path).exists():
            return True
        
        background_filename = Path(background_path).name
        
        try:
            # Try to download from Google Drive first
            if self.drive_service:
                results = self.drive_service.files().list(
                    q=f"name='{background_filename}' and parents in '{settings.GOOGLE_DRIVE_FOLDER_ID}'",
                    spaces='drive'
                ).execute()
                
                files = results.get('files', [])
                if files:
                    file_id = files[0]['id']
                    content = self.drive_service.files().get_media(fileId=file_id).execute()
                    
                    Path(background_path).parent.mkdir(parents=True, exist_ok=True)
                    async with aiofiles.open(background_path, 'wb') as f:
                        await f.write(content)
                    
                    self.logger.info(f"Downloaded background from Drive: {background_filename}")
                    return True
            
            # Fallback: could implement download from public URLs if needed
            self.logger.warning(f"Background not found in Drive: {background_filename}")
            return False
            
        except Exception as e:
            self.logger.error(f"Failed to download background: {e}")
            return False