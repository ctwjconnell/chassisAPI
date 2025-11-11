from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from uuid import UUID

class BaseSchema(BaseModel):
    """Base schema with common fields"""
    id: UUID
    created_at: datetime
    
    class Config:
        from_attributes = True
