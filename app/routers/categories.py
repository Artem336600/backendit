"""Categories — public read-only"""
from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app import models, schemas

router = APIRouter(prefix="/categories", tags=["Categories"])


@router.get("", response_model=List[schemas.CategoryOut], summary="List all categories with item counts")
def list_categories(db: Session = Depends(get_db)):
    return db.query(models.Category).all()
