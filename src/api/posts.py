from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from uuid import UUID
from ..config.database import get_db
from ..models.post import Post
from ..schemas.post import PostCreate, PostUpdate, Post as PostSchema, PostWithImages, PostWithEmbeddings

router = APIRouter(prefix="/posts", tags=["Posts"])

@router.post("/", response_model=PostSchema)
async def create_post(
    post: PostCreate,
    db: Session = Depends(get_db)
):
    """Create a new post"""
    try:
        db_post = Post(**post.dict())
        db.add(db_post)
        db.commit()
        db.refresh(db_post)
        return db_post
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to create post: {str(e)}")

@router.get("/", response_model=List[PostSchema])
async def get_posts(
    skip: int = 0,
    limit: int = 100,
    thread_id: Optional[UUID] = None,
    page_id: Optional[UUID] = None,
    db: Session = Depends(get_db)
):
    """Get posts with optional filtering"""
    try:
        query = db.query(Post)
        
        if thread_id:
            query = query.filter(Post.thread_id == thread_id)
        if page_id:
            query = query.filter(Post.page_id == page_id)
        
        posts = query.offset(skip).limit(limit).all()
        return posts
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch posts: {str(e)}")

@router.get("/{post_id}", response_model=PostSchema)
async def get_post(
    post_id: UUID,
    db: Session = Depends(get_db)
):
    """Get a specific post by ID"""
    try:
        post = db.query(Post).filter(Post.id == post_id).first()
        if not post:
            raise HTTPException(status_code=404, detail="Post not found")
        return post
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch post: {str(e)}")

@router.get("/{post_id}/images", response_model=PostWithImages)
async def get_post_with_images(
    post_id: UUID,
    db: Session = Depends(get_db)
):
    """Get a post with its images"""
    try:
        post = db.query(Post).filter(Post.id == post_id).first()
        if not post:
            raise HTTPException(status_code=404, detail="Post not found")
        return post
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch post with images: {str(e)}")

@router.get("/{post_id}/embeddings", response_model=PostWithEmbeddings)
async def get_post_with_embeddings(
    post_id: UUID,
    db: Session = Depends(get_db)
):
    """Get a post with its embeddings"""
    try:
        post = db.query(Post).filter(Post.id == post_id).first()
        if not post:
            raise HTTPException(status_code=404, detail="Post not found")
        return post
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch post with embeddings: {str(e)}")

@router.put("/{post_id}", response_model=PostSchema)
async def update_post(
    post_id: UUID,
    post_update: PostUpdate,
    db: Session = Depends(get_db)
):
    """Update a post"""
    try:
        post = db.query(Post).filter(Post.id == post_id).first()
        if not post:
            raise HTTPException(status_code=404, detail="Post not found")
        
        update_data = post_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(post, field, value)
        
        db.commit()
        db.refresh(post)
        return post
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to update post: {str(e)}")

@router.delete("/{post_id}")
async def delete_post(
    post_id: UUID,
    db: Session = Depends(get_db)
):
    """Delete a post"""
    try:
        post = db.query(Post).filter(Post.id == post_id).first()
        if not post:
            raise HTTPException(status_code=404, detail="Post not found")
        
        db.delete(post)
        db.commit()
        return {"message": "Post deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to delete post: {str(e)}")

@router.get("/search/{search_term}")
async def search_posts(
    search_term: str,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """Search posts by content"""
    try:
        posts = db.query(Post).filter(
            Post.content.ilike(f"%{search_term}%")
        ).limit(limit).all()
        return posts
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Search failed: {str(e)}")

@router.get("/unvectorized/list")
async def get_unvectorized_posts(
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get posts that haven't been vectorized yet"""
    try:
        posts = db.query(Post).filter(
            Post.is_vectorized == False
        ).limit(limit).all()
        return posts
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch unvectorized posts: {str(e)}")
