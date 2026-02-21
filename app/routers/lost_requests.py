"""Lost requests — Loser registers a search request"""
from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app import models, schemas, auth

router = APIRouter(prefix="/lost-requests", tags=["Lost Requests"])


@router.post("", response_model=schemas.LostRequestOut, status_code=201, summary="Loser: register a lost item search")
def create_lost_request(
    body: schemas.LostRequestCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    req = models.LostRequest(
        **body.model_dump(),
        user_id=current_user.id,
        status=models.LostRequestStatus.active,
    )
    db.add(req)
    db.commit()
    db.refresh(req)
    return req


@router.get("/my", response_model=List[schemas.LostRequestOut], summary="List current user's lost requests")
def my_lost_requests(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    return (
        db.query(models.LostRequest)
        .filter(models.LostRequest.user_id == current_user.id)
        .order_by(models.LostRequest.created_at.desc())
        .all()
    )
