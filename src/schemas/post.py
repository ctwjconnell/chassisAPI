from pydantic import BaseModel
from typing import Optional, List
from uuid import UUID
from datetime import datetime

class PostBase(BaseModel):
    content: str
    timestamp: Optional[str] = None
    year: Optional[int] = None
    is_vectorized: Optional[bool] = False

class PostCreate(PostBase):
    thread_id: UUID
    page_id: Optional[UUID] = None

class PostUpdate(BaseModel):
    content: Optional[str] = None
    timestamp: Optional[str] = None
    year: Optional[int] = None
    is_vectorized: Optional[bool] = None

class Post(PostBase):
    id: UUID
    thread_id: UUID
    page_id: Optional[UUID] = None
    created_at: datetime
    
    class Config:
        from_attributes = True

class PostWithImages(Post):
    images: List['Image'] = []

class PostWithEmbeddings(Post):
    chunked_embeddings: List['ChunkedEmbedding'] = []
