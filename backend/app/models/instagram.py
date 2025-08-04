from pydantic import BaseModel
from typing import Optional

class InstagramMediaResponse(BaseModel):
    id: str

class InstagramPublishResponse(BaseModel):
    id: str

class InstagramPostRequest(BaseModel):
    video_url: str
    caption: str