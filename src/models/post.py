from sqlalchemy import Column, String, Integer, Boolean, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .base import BaseModel
from ..config.database import Base
import uuid

class Post(Base, BaseModel):
    __tablename__ = "posts"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    thread_id = Column(UUID(as_uuid=True), ForeignKey("threads.id"), nullable=False)
    content = Column(String, nullable=False)
    timestamp = Column(String, nullable=True)
    page_id = Column(UUID(as_uuid=True), ForeignKey("pages.id"), nullable=True)
    year = Column(Integer, nullable=True)
    is_vectorized = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    thread = relationship("Thread", back_populates="posts")
    page = relationship("Page", back_populates="posts")
    images = relationship("Image", back_populates="post")
    chunked_embeddings = relationship("ChunkedEmbedding", back_populates="post")
