import enum
from datetime import datetime
from sqlalchemy import (
    Column, String, Integer, DateTime, ForeignKey, Text,
    Enum as SAEnum, Boolean, func
)
from sqlalchemy.orm import relationship, DeclarativeBase


class Base(DeclarativeBase):
    pass


class UserRole(str, enum.Enum):
    user = "user"
    admin = "admin"


class ItemStatus(str, enum.Enum):
    on_moderation = "on_moderation"
    active = "active"
    returned = "returned"
    deleted = "deleted"


class ClaimStatus(str, enum.Enum):
    pending = "pending"
    approved = "approved"
    rejected = "rejected"
    appeal_pending = "appeal_pending"


class LostRequestStatus(str, enum.Enum):
    active = "active"
    closed = "closed"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    telegram_id = Column(Integer, unique=True, index=True, nullable=False)
    username = Column(String(64), nullable=True)
    first_name = Column(String(128), nullable=True)
    role = Column(SAEnum(UserRole), default=UserRole.user, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, server_default=func.now())

    items = relationship("Item", back_populates="finder", foreign_keys="Item.finder_id")
    claims = relationship("Claim", back_populates="claimant")
    lost_requests = relationship("LostRequest", back_populates="user")


class Category(Base):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(64), nullable=False)
    emoji = Column(String(8), nullable=False, default="📦")
    items_count = Column(Integer, default=0, nullable=False)

    items = relationship("Item", back_populates="category")


class Location(Base):
    __tablename__ = "locations"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(128), nullable=False)
    address = Column(String(256), nullable=True)

    items = relationship("Item", back_populates="location")


class Item(Base):
    __tablename__ = "items"

    id = Column(Integer, primary_key=True, index=True)
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=False)
    location_id = Column(Integer, ForeignKey("locations.id"), nullable=True)
    finder_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    name = Column(String(256), nullable=False)
    description = Column(Text, nullable=True)
    # Signs are hidden from regular users; only admin & finder can see
    signs = Column(Text, nullable=True)
    photo_url = Column(String(512), nullable=True)
    where_found = Column(String(256), nullable=True)

    status = Column(SAEnum(ItemStatus), default=ItemStatus.on_moderation, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, server_default=func.now())
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    category = relationship("Category", back_populates="items")
    location = relationship("Location", back_populates="items")
    finder = relationship("User", back_populates="items", foreign_keys=[finder_id])
    claims = relationship("Claim", back_populates="item")


class Claim(Base):
    __tablename__ = "claims"

    id = Column(Integer, primary_key=True, index=True)
    item_id = Column(Integer, ForeignKey("items.id"), nullable=False)
    claimant_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    private_signs = Column(Text, nullable=False)
    photo_url = Column(String(512), nullable=True)
    comment = Column(Text, nullable=True)
    appeal_message = Column(Text, nullable=True)

    status = Column(SAEnum(ClaimStatus), default=ClaimStatus.pending, nullable=False)
    admin_comment = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, server_default=func.now())
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    item = relationship("Item", back_populates="claims")
    claimant = relationship("User", back_populates="claims")


class LostRequest(Base):
    __tablename__ = "lost_requests"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    name = Column(String(256), nullable=False)
    signs = Column(Text, nullable=True)
    photo_url = Column(String(512), nullable=True)

    status = Column(SAEnum(LostRequestStatus), default=LostRequestStatus.active, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, server_default=func.now())

    user = relationship("User", back_populates="lost_requests")
