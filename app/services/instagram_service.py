import httpx
import logging
import asyncio
from typing import Optional
from app.core.config import settings

class InstagramService:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.base_url = "https://graph.facebook.com/v18.0"
        self.access_token = settings.INSTAGRAM_ACCESS_TOKEN
        self.user_id = settings.INSTAGRAM_USER_ID
    
    async def create_and_publish_media(self, video_url: str, caption: str) -> str:
        """Create media container and publish to Instagram"""
        try:
            # Step 1: Create media container
            container_id = await self.create_media_container(video_url, caption)
            
            if not container_id:
                raise Exception("Failed to create media container")
            
            # Step 2: Wait for media processing (Instagram needs time to process video)
            await self._wait_for_media_processing(container_id)
            
            # Step 3: Publish media
            post_id = await self.publish_media(container_id)
            
            if not post_id:
                raise Exception("Failed to publish media")
            
            self.logger.info(f"Successfully posted to Instagram: {post_id}")
            return post_id
            
        except Exception as e:
            self.logger.error(f"Instagram posting failed: {e}")
            raise
    
    async def create_media_container(self, video_url: str, caption: str) -> Optional[str]:
        """Create a media container for the video"""
        try:
            url = f"{self.base_url}/{self.user_id}/media"
            
            data = {
                'video_url': video_url,
                'caption': caption,
                'media_type': 'REELS',  # Use REELS for better reach
                'access_token': self.access_token
            }
            
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(url, data=data)
                response.raise_for_status()
                
                result = response.json()
                
                if 'id' in result:
                    container_id = result['id']
                    self.logger.info(f"Created media container: {container_id}")
                    return container_id
                else:
                    self.logger.error(f"Instagram API error: {result}")
                    return None
                    
        except Exception as e:
            self.logger.error(f"Failed to create media container: {e}")
            return None
    
    async def publish_media(self, container_id: str) -> Optional[str]:
        """Publish the media container"""
        try:
            url = f"{self.base_url}/{self.user_id}/media_publish"
            
            data = {
                'creation_id': container_id,
                'access_token': self.access_token
            }
            
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(url, data=data)
                response.raise_for_status()
                
                result = response.json()
                
                if 'id' in result:
                    post_id = result['id']
                    self.logger.info(f"Published media: {post_id}")
                    return post_id
                else:
                    self.logger.error(f"Instagram publish error: {result}")
                    return None
                    
        except Exception as e:
            self.logger.error(f"Failed to publish media: {e}")
            return None
    
    async def _wait_for_media_processing(self, container_id: str, max_wait_time: int = 300):
        """Wait for Instagram to process the video"""
        wait_time = 10  # Start with 10 seconds
        total_waited = 0
        
        while total_waited < max_wait_time:
            try:
                status = await self.get_media_status(container_id)
                
                if status == 'FINISHED':
                    self.logger.info(f"Media processing completed: {container_id}")
                    return
                elif status == 'ERROR':
                    raise Exception("Media processing failed on Instagram")
                elif status == 'IN_PROGRESS':
                    self.logger.info(f"Media still processing, waiting {wait_time}s...")
                    await asyncio.sleep(wait_time)
                    total_waited += wait_time
                    wait_time = min(wait_time * 1.2, 30)  # Exponential backoff, max 30s
                else:
                    self.logger.warning(f"Unknown media status: {status}")
                    await asyncio.sleep(wait_time)
                    total_waited += wait_time
                    
            except Exception as e:
                self.logger.error(f"Error checking media status: {e}")
                await asyncio.sleep(wait_time)
                total_waited += wait_time
        
        raise Exception(f"Media processing timeout after {max_wait_time}s")
    
    async def get_media_status(self, container_id: str) -> str:
        """Get the status of media processing"""
        try:
            url = f"{self.base_url}/{container_id}"
            params = {
                'fields': 'status_code',
                'access_token': self.access_token
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.get(url, params=params)
                response.raise_for_status()
                
                result = response.json()
                status_code = result.get('status_code', 'UNKNOWN')
                
                return status_code
                
        except Exception as e:
            self.logger.error(f"Failed to get media status: {e}")
            return 'UNKNOWN'
    
    async def get_user_info(self) -> dict:
        """Get Instagram user information"""
        try:
            url = f"{self.base_url}/{self.user_id}"
            params = {
                'fields': 'id,username,account_type,media_count',
                'access_token': self.access_token
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.get(url, params=params)
                response.raise_for_status()
                
                return response.json()
                
        except Exception as e:
            self.logger.error(f"Failed to get user info: {e}")
            return {}
    
    async def get_media_insights(self, media_id: str) -> dict:
        """Get insights for a published media (requires business account)"""
        try:
            url = f"{self.base_url}/{media_id}/insights"
            params = {
                'metric': 'impressions,reach,likes,comments,shares,saves',
                'access_token': self.access_token
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.get(url, params=params)
                response.raise_for_status()
                
                return response.json()
                
        except Exception as e:
            self.logger.error(f"Failed to get media insights: {e}")
            return {}
    
    def validate_access_token(self) -> bool:
        """Validate Instagram access token"""
        try:
            import asyncio
            loop = asyncio.get_event_loop()
            user_info = loop.run_until_complete(self.get_user_info())
            return 'id' in user_info
        except:
            return False