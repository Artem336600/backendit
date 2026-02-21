"""Users — current user profile"""
from fastapi import APIRouter, Depends
from app import models, schemas, auth

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/me", response_model=schemas.UserOut, summary="Get current user profile")
def get_me(current_user: models.User = Depends(auth.get_current_user)):
    return current_user
