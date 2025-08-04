import httpx
import logging
from typing import Optional
from app.core.config import settings

class TelegramService:
    def __init__(self):
        self.base_url = f"https://api.telegram.org/bot{settings.TELEGRAM_BOT_TOKEN}"
        self.logger = logging.getLogger(__name__)
    
    async def get_file_url(self, file_id: str) -> str:
        async with httpx.AsyncClient() as client:
            # Get file info
            response = await client.get(f"{self.base_url}/getFile", params={"file_id": file_id})
            response.raise_for_status()
            
            file_data = response.json()
            if not file_data.get("ok"):
                raise Exception(f"Telegram API error: {file_data.get('description')}")
            
            file_path = file_data["result"]["file_path"]
            file_url = f"https://api.telegram.org/file/bot{settings.TELEGRAM_BOT_TOKEN}/{file_path}"
            
            self.logger.info(f"Got Telegram file URL: {file_url}")
            return file_url
    
    async def send_message(self, chat_id: int, text: str) -> bool:
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.base_url}/sendMessage",
                    json={
                        "chat_id": chat_id,
                        "text": text,
                        "parse_mode": "HTML"
                    }
                )
                response.raise_for_status()
                
                result = response.json()
                return result.get("ok", False)
        except Exception as e:
            self.logger.error(f"Failed to send Telegram message: {e}")
            return False
    
    async def download_file(self, file_url: str, file_path: str) -> bool:
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(file_url)
                response.raise_for_status()
                
                with open(file_path, "wb") as f:
                    f.write(response.content)
                
                self.logger.info(f"Downloaded file to: {file_path}")
                return True
                
        except Exception as e:
            self.logger.error(f"Failed to download file: {e}")
            return False