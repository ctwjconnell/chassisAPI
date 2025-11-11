from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from uuid import UUID
from ..config.database import get_db
from ..models.image import Image
from ..schemas.image import ImageCreate, ImageUpdate, Image as ImageSchema

router = APIRouter(prefix="/images", tags=["Images"])

@router.post("/", response_model=ImageSchema)
async def create_image(
    image: ImageCreate,
    db: Session = Depends(get_db)
):
    """Create a new image"""
    try:
        db_image = Image(**image.dict())
        db.add(db_image)
        db.commit()
        db.refresh(db_image)
        return db_image
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to create image: {str(e)}")

@router.get("/", response_model=List[ImageSchema])
async def get_images(
    skip: int = 0,
    limit: int = 100,
    post_id: Optional[UUID] = None,
    location: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get images with optional filtering"""
    try:
        query = db.query(Image)
        
        if post_id:
            query = query.filter(Image.post_id == post_id)
        if location:
            query = query.filter(Image.location.ilike(f"%{location}%"))
        
        images = query.offset(skip).limit(limit).all()
        return images
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch images: {str(e)}")

@router.get("/{image_id}", response_model=ImageSchema)
async def get_image(
    image_id: UUID,
    db: Session = Depends(get_db)
):
    """Get a specific image by ID"""
    try:
        image = db.query(Image).filter(Image.id == image_id).first()
        if not image:
            raise HTTPException(status_code=404, detail="Image not found")
        return image
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch image: {str(e)}")

@router.get("/post/{post_id}")
async def get_images_by_post(
    post_id: UUID,
    db: Session = Depends(get_db)
):
    """Get all images for a specific post"""
    try:
        images = db.query(Image).filter(Image.post_id == post_id).all()
        return images
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch images: {str(e)}")

@router.get("/location/{location}")
async def get_images_by_location(
    location: str,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """Get images by location"""
    try:
        images = db.query(Image).filter(
            Image.location.ilike(f"%{location}%")
        ).limit(limit).all()
        return images
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch images: {str(e)}")

@router.put("/{image_id}", response_model=ImageSchema)
async def update_image(
    image_id: UUID,
    image_update: ImageUpdate,
    db: Session = Depends(get_db)
):
    """Update an image"""
    try:
        image = db.query(Image).filter(Image.id == image_id).first()
        if not image:
            raise HTTPException(status_code=404, detail="Image not found")
        
        update_data = image_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(image, field, value)
        
        db.commit()
        db.refresh(image)
        return image
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to update image: {str(e)}")

@router.delete("/{image_id}")
async def delete_image(
    image_id: UUID,
    db: Session = Depends(get_db)
):
    """Delete an image"""
    try:
        image = db.query(Image).filter(Image.id == image_id).first()
        if not image:
            raise HTTPException(status_code=404, detail="Image not found")
        
        db.delete(image)
        db.commit()
        return {"message": "Image deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to delete image: {str(e)}")
