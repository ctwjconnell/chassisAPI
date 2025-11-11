from pydantic import BaseModel
from typing import Optional, List
from uuid import UUID
from datetime import datetime

class ThreadBase(BaseModel):
    url: str
    title: str
    post_count: Optional[int] = 0
    pages: Optional[int] = 0

class ThreadCreate(ThreadBase):
    pass

class ThreadUpdate(BaseModel):
    url: Optional[str] = None
    title: Optional[str] = None
    post_count: Optional[int] = None
    pages: Optional[int] = None

class Thread(ThreadBase):
    id: UUID
    created_at: datetime
    
    class Config:
        from_attributes = True

class ThreadWithPosts(Thread):
    posts: List['Post'] = []

class ThreadWithPages(Thread):
    pages: List['Page'] = []
