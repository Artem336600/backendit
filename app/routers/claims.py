"""Claims — Loser submits claim and appeal"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app import models, schemas, auth

router = APIRouter(prefix="/claims", tags=["Claims"])


@router.post("", response_model=schemas.ClaimOut, status_code=201, summary="Loser: submit claim for a found item")
def create_claim(
    body: schemas.ClaimCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    item = db.query(models.Item).filter(models.Item.id == body.item_id).first()
    if not item or item.status != models.ItemStatus.active:
        raise HTTPException(status_code=404, detail="Item not found or not available")

    # One claim per user per item
    existing = (
        db.query(models.Claim)
        .filter(
            models.Claim.item_id == body.item_id,
            models.Claim.claimant_id == current_user.id,
            models.Claim.status.notin_([models.ClaimStatus.rejected]),
        )
        .first()
    )
    if existing:
        raise HTTPException(status_code=409, detail="You already have an active claim for this item")

    claim = models.Claim(
        **body.model_dump(),
        claimant_id=current_user.id,
        status=models.ClaimStatus.pending,
    )
    db.add(claim)
    db.commit()
    db.refresh(claim)
    return claim


@router.post("/{claim_id}/appeal", response_model=schemas.ClaimOut, summary="Appeal a rejected claim")
def appeal_claim(
    claim_id: int,
    body: schemas.AppealCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    claim = (
        db.query(models.Claim)
        .filter(models.Claim.id == claim_id, models.Claim.claimant_id == current_user.id)
        .first()
    )
    if not claim:
        raise HTTPException(status_code=404, detail="Claim not found")
    if claim.status != models.ClaimStatus.rejected:
        raise HTTPException(status_code=400, detail="Only rejected claims can be appealed")

    claim.appeal_message = body.message
    claim.status = models.ClaimStatus.appeal_pending
    db.commit()
    db.refresh(claim)
    return claim


@router.get("/my", response_model=List[schemas.ClaimOut], summary="List current user's claims")
def my_claims(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    return (
        db.query(models.Claim)
        .filter(models.Claim.claimant_id == current_user.id)
        .order_by(models.Claim.created_at.desc())
        .all()
    )
