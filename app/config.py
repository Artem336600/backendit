from pydantic_settings import BaseSettings, SettingsConfigDict
import os


class Settings(BaseSettings):
    # На Vercel файловая система только для чтения, поэтому используем /tmp для БД и загрузок
    IS_VERCEL: bool = os.environ.get("VERCEL") == "1"
    
    _db_default = "sqlite:////tmp/lost_found.db" if os.environ.get("VERCEL") == "1" else "sqlite:///./lost_found.db"
    _uploads_default = "/tmp/uploads" if os.environ.get("VERCEL") == "1" else "./uploads"

    DATABASE_URL: str = _db_default
    SECRET_KEY: str = "dev-secret-key-change-in-production-please"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 10080  # 7 days
    BOT_TOKEN: str = ""
    ADMIN_TELEGRAM_IDS: str = ""  # comma-separated
    UPLOADED_FILES_DIR: str = _uploads_default

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    @property
    def admin_ids(self) -> list[int]:
        if not self.ADMIN_TELEGRAM_IDS:
            return []
        return [int(x.strip()) for x in self.ADMIN_TELEGRAM_IDS.split(",") if x.strip()]


settings = Settings()

# Ensure uploads directory exists (only if not on Vercel or in /tmp)
try:
    os.makedirs(settings.UPLOADED_FILES_DIR, exist_ok=True)
except Exception:
    pass
