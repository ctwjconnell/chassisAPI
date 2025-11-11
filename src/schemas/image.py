from pydantic import BaseModel
from typing import Optional
from uuid import UUID
from datetime import datetime

class ImageBase(BaseModel):
    url: str
    location: Optional[str] = None

class ImageCreate(ImageBase):
    post_id: UUID

class ImageUpdate(BaseModel):
    url: Optional[str] = None
    location: Optional[str] = None

class Image(ImageBase):
    id: UUID
    post_id: UUID
    created_at: datetime
    
    class Config:
        from_attributes = True
