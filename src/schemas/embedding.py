from pydantic import BaseModel
from typing import List
from datetime import datetime

class ChunkedEmbeddingBase(BaseModel):
    chunk_index: int
    chunk_text: str
    vector: List[float]

class ChunkedEmbeddingCreate(ChunkedEmbeddingBase):
    post_id: str

class ChunkedEmbedding(ChunkedEmbeddingBase):
    id: int
    post_id: str
    created_at: datetime
    
    class Config:
        from_attributes = True

class EmbeddingSearchRequest(BaseModel):
    query: str
    limit: int = 10
    threshold: float = 0.7

class EmbeddingSearchResult(BaseModel):
    chunk_text: str
    similarity_score: float
    post_id: str
    chunk_index: int
