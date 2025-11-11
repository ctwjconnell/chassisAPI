from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from uuid import UUID
from ..config.database import get_db
from ..models.thread import Thread
from ..schemas.thread import ThreadCreate, ThreadUpdate, Thread as ThreadSchema, ThreadWithPosts, ThreadWithPages

router = APIRouter(prefix="/threads", tags=["Threads"])

@router.post("/", response_model=ThreadSchema)
async def create_thread(
    thread: ThreadCreate,
    db: Session = Depends(get_db)
):
    """Create a new thread"""
    try:
        db_thread = Thread(**thread.dict())
        db.add(db_thread)
        db.commit()
        db.refresh(db_thread)
        return db_thread
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to create thread: {str(e)}")

@router.get("/", response_model=List[ThreadSchema])
async def get_threads(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get all threads with pagination"""
    try:
        threads = db.query(Thread).offset(skip).limit(limit).all()
        return threads
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch threads: {str(e)}")

@router.get("/{thread_id}", response_model=ThreadSchema)
async def get_thread(
    thread_id: UUID,
    db: Session = Depends(get_db)
):
    """Get a specific thread by ID"""
    try:
        thread = db.query(Thread).filter(Thread.id == thread_id).first()
        if not thread:
            raise HTTPException(status_code=404, detail="Thread not found")
        return thread
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch thread: {str(e)}")

@router.get("/{thread_id}/posts", response_model=ThreadWithPosts)
async def get_thread_with_posts(
    thread_id: UUID,
    db: Session = Depends(get_db)
):
    """Get a thread with its posts"""
    try:
        thread = db.query(Thread).filter(Thread.id == thread_id).first()
        if not thread:
            raise HTTPException(status_code=404, detail="Thread not found")
        return thread
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch thread with posts: {str(e)}")

@router.get("/{thread_id}/pages", response_model=ThreadWithPages)
async def get_thread_with_pages(
    thread_id: UUID,
    db: Session = Depends(get_db)
):
    """Get a thread with its pages"""
    try:
        thread = db.query(Thread).filter(Thread.id == thread_id).first()
        if not thread:
            raise HTTPException(status_code=404, detail="Thread not found")
        return thread
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch thread with pages: {str(e)}")

@router.put("/{thread_id}", response_model=ThreadSchema)
async def update_thread(
    thread_id: UUID,
    thread_update: ThreadUpdate,
    db: Session = Depends(get_db)
):
    """Update a thread"""
    try:
        thread = db.query(Thread).filter(Thread.id == thread_id).first()
        if not thread:
            raise HTTPException(status_code=404, detail="Thread not found")
        
        update_data = thread_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(thread, field, value)
        
        db.commit()
        db.refresh(thread)
        return thread
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to update thread: {str(e)}")

@router.delete("/{thread_id}")
async def delete_thread(
    thread_id: UUID,
    db: Session = Depends(get_db)
):
    """Delete a thread"""
    try:
        thread = db.query(Thread).filter(Thread.id == thread_id).first()
        if not thread:
            raise HTTPException(status_code=404, detail="Thread not found")
        
        db.delete(thread)
        db.commit()
        return {"message": "Thread deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to delete thread: {str(e)}")
