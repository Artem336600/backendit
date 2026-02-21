from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, ConfigDict


# ─── Auth ───────────────────────────────────────────────────────────────────

class TelegramAuthRequest(BaseModel):
    init_data: str = ""
    # Dev-mode: pass telegram_id directly (disabled in production)
    telegram_id: Optional[int] = None
    username: Optional[str] = None
    first_name: Optional[str] = None


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str


# ─── User ───────────────────────────────────────────────────────────────────

class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    telegram_id: int
    username: Optional[str]
    first_name: Optional[str]
    role: str
    created_at: datetime


# ─── Category ───────────────────────────────────────────────────────────────

class CategoryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    emoji: str
    items_count: int


# ─── Location ───────────────────────────────────────────────────────────────

class LocationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    address: Optional[str]


# ─── Item ───────────────────────────────────────────────────────────────────

class ItemCreate(BaseModel):
    category_id: int
    location_id: int
    name: str
    description: Optional[str] = None
    signs: Optional[str] = None
    photo_url: Optional[str] = None
    where_found: Optional[str] = None


class ItemPublicOut(BaseModel):
    """Public view — signs and photo are hidden."""
    model_config = ConfigDict(from_attributes=True)
    id: int
    category_id: int
    name: str
    status: str
    created_at: datetime


class ItemAdminOut(BaseModel):
    """Full view for admin."""
    model_config = ConfigDict(from_attributes=True)
    id: int
    category_id: int
    location_id: Optional[int]
    finder_id: int
    name: str
    description: Optional[str]
    signs: Optional[str]
    photo_url: Optional[str]
    where_found: Optional[str]
    status: str
    created_at: datetime
    updated_at: Optional[datetime]


class ItemStatusUpdate(BaseModel):
    status: str
    name: Optional[str] = None
    description: Optional[str] = None
    signs: Optional[str] = None
    location_id: Optional[int] = None


# ─── Claim ──────────────────────────────────────────────────────────────────

class ClaimCreate(BaseModel):
    item_id: int
    private_signs: str
    photo_url: Optional[str] = None
    comment: Optional[str] = None


class AppealCreate(BaseModel):
    message: str


class ClaimOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    item_id: int
    claimant_id: int
    private_signs: str
    photo_url: Optional[str]
    comment: Optional[str]
    appeal_message: Optional[str]
    status: str
    admin_comment: Optional[str]
    created_at: datetime


class ClaimStatusUpdate(BaseModel):
    status: str
    admin_comment: Optional[str] = None


# ─── Lost Request ────────────────────────────────────────────────────────────

class LostRequestCreate(BaseModel):
    name: str
    signs: Optional[str] = None
    photo_url: Optional[str] = None


class LostRequestOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    user_id: int
    name: str
    signs: Optional[str]
    photo_url: Optional[str]
    status: str
    created_at: datetime


# ─── Upload ─────────────────────────────────────────────────────────────────

class UploadResponse(BaseModel):
    url: str
    filename: str
