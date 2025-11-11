from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from uuid import UUID
from ..config.database import get_db
from ..models.page import Page
from ..schemas.page import PageCreate, PageUpdate, Page as PageSchema, PageWithPosts

router = APIRouter(prefix="/pages", tags=["Pages"])

@router.post("/", response_model=PageSchema)
async def create_page(
    page: PageCreate,
    db: Session = Depends(get_db)
):
    """Create a new page"""
    try:
        db_page = Page(**page.dict())
        db.add(db_page)
        db.commit()
        db.refresh(db_page)
        return db_page
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to create page: {str(e)}")

@router.get("/", response_model=List[PageSchema])
async def get_pages(
    skip: int = 0,
    limit: int = 100,
    thread_id: Optional[UUID] = None,
    db: Session = Depends(get_db)
):
    """Get pages with optional filtering"""
    try:
        query = db.query(Page)
        
        if thread_id:
            query = query.filter(Page.thread_id == thread_id)
        
        pages = query.offset(skip).limit(limit).all()
        return pages
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch pages: {str(e)}")

@router.get("/{page_id}", response_model=PageSchema)
async def get_page(
    page_id: UUID,
    db: Session = Depends(get_db)
):
    """Get a specific page by ID"""
    try:
        page = db.query(Page).filter(Page.id == page_id).first()
        if not page:
            raise HTTPException(status_code=404, detail="Page not found")
        return page
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch page: {str(e)}")

@router.get("/{page_id}/posts", response_model=PageWithPosts)
async def get_page_with_posts(
    page_id: UUID,
    db: Session = Depends(get_db)
):
    """Get a page with its posts"""
    try:
        page = db.query(Page).filter(Page.id == page_id).first()
        if not page:
            raise HTTPException(status_code=404, detail="Page not found")
        return page
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch page with posts: {str(e)}")

@router.get("/thread/{thread_id}/page/{page_number}")
async def get_page_by_number(
    thread_id: UUID,
    page_number: int,
    db: Session = Depends(get_db)
):
    """Get a specific page by thread ID and page number"""
    try:
        page = db.query(Page).filter(
            Page.thread_id == thread_id,
            Page.page_number == page_number
        ).first()
        if not page:
            raise HTTPException(status_code=404, detail="Page not found")
        return page
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch page: {str(e)}")

@router.put("/{page_id}", response_model=PageSchema)
async def update_page(
    page_id: UUID,
    page_update: PageUpdate,
    db: Session = Depends(get_db)
):
    """Update a page"""
    try:
        page = db.query(Page).filter(Page.id == page_id).first()
        if not page:
            raise HTTPException(status_code=404, detail="Page not found")
        
        update_data = page_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(page, field, value)
        
        db.commit()
        db.refresh(page)
        return page
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to update page: {str(e)}")

@router.delete("/{page_id}")
async def delete_page(
    page_id: UUID,
    db: Session = Depends(get_db)
):
    """Delete a page"""
    try:
        page = db.query(Page).filter(Page.id == page_id).first()
        if not page:
            raise HTTPException(status_code=404, detail="Page not found")
        
        db.delete(page)
        db.commit()
        return {"message": "Page deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to delete page: {str(e)}")
