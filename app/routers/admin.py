"""Admin router — full CRUD on items, claims, lost-requests"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app import models, schemas, auth

router = APIRouter(prefix="/admin", tags=["Admin"])


# ─── Items ──────────────────────────────────────────────────────────────────

@router.get("/items", response_model=List[schemas.ItemAdminOut], summary="Admin: list items by status")
def admin_list_items(
    status: Optional[str] = Query(None, description="Filter by status"),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
    _: models.User = Depends(auth.get_current_admin),
):
    q = db.query(models.Item)
    if status:
        try:
            s = models.ItemStatus(status)
        except ValueError:
            raise HTTPException(status_code=400, detail=f"Invalid status: {status}")
        q = q.filter(models.Item.status == s)
    return q.order_by(models.Item.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()


@router.patch("/items/{item_id}", response_model=schemas.ItemAdminOut, summary="Admin: update item status or fields")
def admin_update_item(
    item_id: int,
    body: schemas.ItemStatusUpdate,
    db: Session = Depends(get_db),
    _: models.User = Depends(auth.get_current_admin),
):
    item = db.query(models.Item).filter(models.Item.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")

    old_status = item.status
    try:
        new_status = models.ItemStatus(body.status)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid status: {body.status}")

    item.status = new_status
    if body.name:
        item.name = body.name
    if body.description is not None:
        item.description = body.description
    if body.signs is not None:
        item.signs = body.signs
    if body.location_id is not None:
        item.location_id = body.location_id

    # Update category counter
    category = db.query(models.Category).filter(models.Category.id == item.category_id).first()
    if category:
        if old_status != models.ItemStatus.active and new_status == models.ItemStatus.active:
            category.items_count = max(0, category.items_count + 1)
        elif old_status == models.ItemStatus.active and new_status != models.ItemStatus.active:
            category.items_count = max(0, category.items_count - 1)

    db.commit()
    db.refresh(item)
    return item


@router.delete("/items/{item_id}", status_code=204, summary="Admin: soft-delete item")
def admin_delete_item(
    item_id: int,
    db: Session = Depends(get_db),
    _: models.User = Depends(auth.get_current_admin),
):
    item = db.query(models.Item).filter(models.Item.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")

    if item.status == models.ItemStatus.active:
        category = db.query(models.Category).filter(models.Category.id == item.category_id).first()
        if category:
            category.items_count = max(0, category.items_count - 1)

    item.status = models.ItemStatus.deleted
    db.commit()


# ─── Claims ──────────────────────────────────────────────────────────────────

@router.get("/claims", response_model=List[schemas.ClaimOut], summary="Admin: list all claims")
def admin_list_claims(
    status: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
    _: models.User = Depends(auth.get_current_admin),
):
    q = db.query(models.Claim)
    if status:
        try:
            s = models.ClaimStatus(status)
        except ValueError:
            raise HTTPException(status_code=400, detail=f"Invalid status: {status}")
        q = q.filter(models.Claim.status == s)
    return q.order_by(models.Claim.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()


@router.patch("/claims/{claim_id}", response_model=schemas.ClaimOut, summary="Admin: approve or reject a claim")
def admin_update_claim(
    claim_id: int,
    body: schemas.ClaimStatusUpdate,
    db: Session = Depends(get_db),
    _: models.User = Depends(auth.get_current_admin),
):
    claim = db.query(models.Claim).filter(models.Claim.id == claim_id).first()
    if not claim:
        raise HTTPException(status_code=404, detail="Claim not found")

    try:
        new_status = models.ClaimStatus(body.status)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid claim status: {body.status}")

    claim.status = new_status
    if body.admin_comment is not None:
        claim.admin_comment = body.admin_comment

    # If approved → mark item as returned, update counter
    if new_status == models.ClaimStatus.approved:
        item = db.query(models.Item).filter(models.Item.id == claim.item_id).first()
        if item:
            if item.status == models.ItemStatus.active:
                category = db.query(models.Category).filter(models.Category.id == item.category_id).first()
                if category:
                    category.items_count = max(0, category.items_count - 1)
            item.status = models.ItemStatus.returned

    db.commit()
    db.refresh(claim)
    return claim


# ─── Lost Requests ────────────────────────────────────────────────────────────

@router.get("/lost-requests", response_model=List[schemas.LostRequestOut], summary="Admin: list all lost-item requests")
def admin_list_lost_requests(
    status: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
    _: models.User = Depends(auth.get_current_admin),
):
    q = db.query(models.LostRequest)
    if status:
        try:
            s = models.LostRequestStatus(status)
        except ValueError:
            raise HTTPException(status_code=400, detail=f"Invalid status: {status}")
        q = q.filter(models.LostRequest.status == s)
    return q.order_by(models.LostRequest.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
