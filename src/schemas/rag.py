from pydantic import BaseModel
from typing import List, Optional
from uuid import UUID

class RAGSearchRequest(BaseModel):
    query: str
    limit: int = 10
    threshold: float = 0.7
    include_metadata: bool = True

class RAGSearchResult(BaseModel):
    content: str
    similarity_score: float
    post_id: UUID
    thread_id: UUID
    thread_title: Optional[str] = None
    page_number: Optional[int] = None
    year: Optional[int] = None

class RAGGenerateRequest(BaseModel):
    query: str
    context_limit: int = 5
    max_tokens: int = 500
    temperature: float = 0.7

class RAGGenerateResponse(BaseModel):
    answer: str
    sources: List[RAGSearchResult]
    query: str
