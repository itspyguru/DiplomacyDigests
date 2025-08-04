from fastapi import APIRouter, HTTPException
import logging
from app.models.instagram import InstagramPostRequest
from app.services.instagram_service import InstagramService

router = APIRouter()
logger = logging.getLogger(__name__)

instagram_service = InstagramService()

@router.post("/post")
async def post_to_instagram(request: InstagramPostRequest):
    try:
        result = await instagram_service.create_and_publish_media(
            request.video_url, 
            request.caption
        )
        
        logger.info(f"Successfully posted to Instagram: {result}")
        return {
            "status": "success",
            "instagram_post_id": result
        }
        
    except Exception as e:
        logger.error(f"Failed to post to Instagram: {e}")
        raise HTTPException(
            status_code=500, 
            detail=f"Failed to post to Instagram: {str(e)}"
        )