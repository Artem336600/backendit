"""Seed database with initial data for development."""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from app.database import SessionLocal, engine
from app import models

def seed():
    models.Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    # Check if already seeded
    if db.query(models.Category).count() > 0:
        print("✅ Database already seeded.")
        db.close()
        return

    # Categories
    categories = [
        models.Category(name="Телефоны", emoji="📱", items_count=0),
        models.Category(name="Ключи", emoji="🔑", items_count=0),
        models.Category(name="Документы", emoji="📄", items_count=0),
        models.Category(name="Кошельки", emoji="👛", items_count=0),
        models.Category(name="Наушники", emoji="🎧", items_count=0),
        models.Category(name="Одежда", emoji="🧥", items_count=0),
        models.Category(name="Животные", emoji="🐾", items_count=0),
        models.Category(name="Прочее", emoji="📦", items_count=0),
    ]
    db.add_all(categories)
    db.commit()

    # Locations
    locations = [
        models.Location(name="Стойка reception, 1 этаж", address="Главный вход"),
        models.Location(name="Охрана, вход B", address="Вход B, цокольный этаж"),
        models.Location(name="Администратор, 3 этаж", address="Кабинет 312"),
        models.Location(name="Гардероб", address="1 этаж, левое крыло"),
    ]
    db.add_all(locations)
    db.commit()

    # Admin user (dev)
    admin = models.User(
        telegram_id=123456789,
        username="admin_dev",
        first_name="Admin",
        role=models.UserRole.admin,
    )
    db.add(admin)
    db.commit()
    db.refresh(admin)

    # Regular user (dev)
    user = models.User(
        telegram_id=987654321,
        username="user_dev",
        first_name="Иван",
        role=models.UserRole.user,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    # Sample items (active)
    phone_cat = db.query(models.Category).filter(models.Category.name == "Телефоны").first()
    keys_cat = db.query(models.Category).filter(models.Category.name == "Ключи").first()
    loc = locations[0]

    item1 = models.Item(
        category_id=phone_cat.id,
        location_id=loc.id,
        finder_id=admin.id,
        name="iPhone 13 чёрный",
        description="Найден в лифте",
        signs="Трещина на нижнем краю экрана, чехол прозрачный",
        photo_url=None,
        where_found="Лифт, 5 этаж",
        status=models.ItemStatus.active,
    )
    item2 = models.Item(
        category_id=keys_cat.id,
        location_id=loc.id,
        finder_id=admin.id,
        name="Связка ключей (3 шт)",
        description="Найдены у кофемашины",
        signs="Брелок в виде собаки, синяя лента",
        photo_url=None,
        where_found="Кухня, 2 этаж",
        status=models.ItemStatus.active,
    )
    db.add_all([item1, item2])

    # Update counters
    phone_cat.items_count = 1
    keys_cat.items_count = 1
    db.commit()

    print("✅ Seed complete!")
    print(f"   Admin telegram_id: {admin.telegram_id}")
    print(f"   User telegram_id:  {user.telegram_id}")
    print(f"   Categories: {db.query(models.Category).count()}")
    print(f"   Locations:  {db.query(models.Location).count()}")
    print(f"   Items:      {db.query(models.Item).count()}")
    db.close()


if __name__ == "__main__":
    seed()
