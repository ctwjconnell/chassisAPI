from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from ..config.database import get_db
from ..schemas.rag import RAGSearchRequest, RAGSearchResult, RAGGenerateRequest, RAGGenerateResponse
from ..services.rag_service import rag_service
from ..services.qdrant_service import qdrant_service

router = APIRouter(prefix="/rag", tags=["RAG"])

@router.get("/health", summary="RAG service health check")
async def rag_health_check():
    """Check the health of RAG service components"""
    try:
        # Test Qdrant connection
        qdrant_info = await qdrant_service.get_collection_info()
        return {
            "status": "healthy",
            "qdrant": {
                "connected": True,
                "collection_info": qdrant_info
            }
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "qdrant": {
                "connected": False,
                "error": str(e)
            }
        }

@router.post("/search", response_model=List[RAGSearchResult])
async def search_similar_content(
    request: RAGSearchRequest,
    db: Session = Depends(get_db)
):
    """Search for similar content using vector similarity"""
    try:
        results = await rag_service.search_similar_content(db, request)
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Search failed: {str(e)}")

@router.post("/generate", response_model=RAGGenerateResponse)
async def generate_answer(
    request: RAGGenerateRequest,
    db: Session = Depends(get_db)
):
    """Generate an answer using RAG"""
    try:
        response = await rag_service.generate_answer(db, request)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Generation failed: {str(e)}")

@router.post("/embed-post/{post_id}")
async def embed_post(
    post_id: str,
    db: Session = Depends(get_db)
):
    """Create embeddings for a post by chunking its content"""
    try:
        from ..models.post import Post
        
        # Get the post
        post = db.query(Post).filter(Post.id == post_id).first()
        if not post:
            raise HTTPException(status_code=404, detail="Post not found")
        
        # Check if already vectorized
        if post.is_vectorized:
            return {"message": "Post already vectorized", "post_id": post_id}
        
        # Create embeddings
        embeddings = await rag_service.chunk_and_embed_post(db, post_id, post.content)
        
        # Mark post as vectorized
        post.is_vectorized = True
        db.commit()
        
        return {
            "message": "Post successfully embedded",
            "post_id": post_id,
            "chunks_created": len(embeddings)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Embedding failed: {str(e)}")

@router.post("/embed-unvectorized")
async def embed_unvectorized_posts(
    limit: int = 10,
    db: Session = Depends(get_db)
):
    """Create embeddings for unvectorized posts"""
    try:
        from ..models.post import Post
        
        # Get unvectorized posts
        posts = db.query(Post).filter(Post.is_vectorized == False).limit(limit).all()
        
        if not posts:
            return {"message": "No unvectorized posts found"}
        
        results = []
        for post in posts:
            try:
                embeddings = await rag_service.chunk_and_embed_post(db, str(post.id), post.content)
                post.is_vectorized = True
                results.append({
                    "post_id": str(post.id),
                    "chunks_created": len(embeddings)
                })
            except Exception as e:
                results.append({
                    "post_id": str(post.id),
                    "error": str(e)
                })
        
        db.commit()
        
        return {
            "message": f"Processed {len(posts)} posts",
            "results": results
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Batch embedding failed: {str(e)}")
