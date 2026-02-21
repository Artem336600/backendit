"""Items — Finder creates, public/admin reads"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app import models, schemas, auth

router = APIRouter(prefix="/items", tags=["Items"])


@router.get("", response_model=List[schemas.ItemPublicOut], summary="Public feed of active found items")
def list_items(
    category_id: Optional[int] = Query(None, description="Filter by category"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    q = db.query(models.Item).filter(models.Item.status == models.ItemStatus.active)
    if category_id:
        q = q.filter(models.Item.category_id == category_id)
    q = q.order_by(models.Item.created_at.desc())
    return q.offset((page - 1) * page_size).limit(page_size).all()


@router.get("/{item_id}", response_model=schemas.ItemPublicOut, summary="Get one item (hidden fields for non-admin)")
def get_item(item_id: int, db: Session = Depends(get_db)):
    item = db.query(models.Item).filter(models.Item.id == item_id).first()
    if not item or item.status == models.ItemStatus.deleted:
        raise HTTPException(status_code=404, detail="Item not found")
    return item


@router.post("", response_model=schemas.ItemPublicOut, status_code=201, summary="Finder: report a found item")
def create_item(
    body: schemas.ItemCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    # Validate foreign keys
    if not db.query(models.Category).filter(models.Category.id == body.category_id).first():
        raise HTTPException(status_code=400, detail="Category not found")
    if body.location_id and not db.query(models.Location).filter(models.Location.id == body.location_id).first():
        raise HTTPException(status_code=400, detail="Location not found")

    item = models.Item(
        **body.model_dump(),
        finder_id=current_user.id,
        status=models.ItemStatus.on_moderation,
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return item
