from pydantic import BaseModel
from typing import Optional, List
from uuid import UUID
from datetime import datetime

class PageBase(BaseModel):
    url: str
    post_count: Optional[int] = 0
    page_number: int

class PageCreate(PageBase):
    thread_id: UUID

class PageUpdate(BaseModel):
    url: Optional[str] = None
    post_count: Optional[int] = None
    page_number: Optional[int] = None

class Page(PageBase):
    id: UUID
    thread_id: UUID
    created_at: datetime
    
    class Config:
        from_attributes = True

class PageWithPosts(Page):
    posts: List['Post'] = []
