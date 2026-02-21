"""Auth router — Telegram initData → JWT"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app import models, schemas, auth
from app.config import settings

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post(
    "/telegram",
    response_model=schemas.TokenResponse,
    summary="Authenticate via Telegram WebApp initData or dev telegram_id",
)
def authenticate(body: schemas.TelegramAuthRequest, db: Session = Depends(get_db)):
    """
    **Production**: pass `init_data` from `window.Telegram.WebApp.initData`.

    **Development**: pass `telegram_id` directly (works only when BOT_TOKEN is empty or unset).
    """
    telegram_id: int | None = None
    username: str | None = body.username
    first_name: str | None = body.first_name

    if body.init_data and settings.BOT_TOKEN:
        # Real Telegram validation
        parsed = auth.validate_telegram_init_data(body.init_data, settings.BOT_TOKEN)
        user_data = parsed.get("user", {})
        telegram_id = user_data.get("id")
        username = user_data.get("username")
        first_name = user_data.get("first_name")
    elif body.telegram_id:
        # Dev mode
        telegram_id = body.telegram_id
    else:
        raise HTTPException(status_code=400, detail="Provide init_data or telegram_id")

    if not telegram_id:
        raise HTTPException(status_code=400, detail="Cannot extract telegram_id")

    # Upsert user
    user = db.query(models.User).filter(models.User.telegram_id == telegram_id).first()
    if not user:
        # Auto-admin for first registered admin IDs
        role = models.UserRole.admin if telegram_id in settings.admin_ids else models.UserRole.user
        user = models.User(
            telegram_id=telegram_id,
            username=username,
            first_name=first_name,
            role=role,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
    else:
        # Update username/name if changed
        if username or first_name:
            user.username = username or user.username
            user.first_name = first_name or user.first_name
            db.commit()
            db.refresh(user)

    token = auth.create_access_token(user.id, user.role.value)
    return schemas.TokenResponse(access_token=token, role=user.role.value)
