"""FastAPI application entry point"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.database import engine
from app import models
from app.routers import auth, categories, locations, items, claims, lost_requests, users, uploads, admin

# ─── Create tables ──────────────────────────────────────────────────────────
try:
    models.Base.metadata.create_all(bind=engine)
except Exception as e:
    print(f"Warning: Could not create tables: {e}")

# ─── App ────────────────────────────────────────────────────────────────────
app = FastAPI(
    title="Lost & Found API",
    description="""
## Lost & Found — система бюро находок

API для Telegram Mini App и бота.

### Роли
- **Public** — чтение категорий, локаций, ленты находок (без JWT)
- **User** — создание находки, подача заявки, апелляция (JWT)
- **Admin** — полная модерация, просмотр скрытых полей (JWT + role=admin)

### Авторизация
1. Вызови `POST /auth/telegram` с `init_data` из Telegram WebApp (или `telegram_id` в dev-режиме)
2. Получи `access_token`
3. Нажми **Authorize 🔒** и вставь: `Bearer <token>`
""",
    version="1.0.0",
    contact={"name": "Lost & Found Dev"},
    openapi_tags=[
        {"name": "Auth", "description": "Telegram initData → JWT"},
        {"name": "Categories", "description": "Категории находок со счётчиком"},
        {"name": "Locations", "description": "Пункты хранения вещей"},
        {"name": "Items", "description": "Лента находок — создание (Finder) и просмотр (Public)"},
        {"name": "Claims", "description": "Заявки на возврат вещи (Loser) + апелляции"},
        {"name": "Lost Requests", "description": "Заявки «я потерял вещь» для поиска"},
        {"name": "Users", "description": "Профиль текущего пользователя"},
        {"name": "Uploads", "description": "Загрузка фото"},
        {"name": "Admin", "description": "🛡 Только для роли admin — модерация, управление"},
    ],
)

# ─── CORS — allow Mini App origin ───────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── Static files (uploaded images) ─────────────────────────────────────────
import os
os.makedirs(settings.UPLOADED_FILES_DIR, exist_ok=True)
app.mount("/static", StaticFiles(directory=settings.UPLOADED_FILES_DIR), name="static")

# ─── Routers ────────────────────────────────────────────────────────────────
app.include_router(auth.router)
app.include_router(categories.router)
app.include_router(locations.router)
app.include_router(items.router)
app.include_router(claims.router)
app.include_router(lost_requests.router)
app.include_router(users.router)
app.include_router(uploads.router)
app.include_router(admin.router)


@app.get("/", tags=["Health"])
def healthcheck():
    return {"status": "ok", "docs": "/docs"}
