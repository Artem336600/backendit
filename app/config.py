from pydantic_settings import BaseSettings, SettingsConfigDict
import os


class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite:///./lost_found.db"
    SECRET_KEY: str = "dev-secret-key-change-in-production-please"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 10080  # 7 days
    BOT_TOKEN: str = ""
    ADMIN_TELEGRAM_IDS: str = ""  # comma-separated
    UPLOADED_FILES_DIR: str = "./uploads"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    @property
    def admin_ids(self) -> list[int]:
        if not self.ADMIN_TELEGRAM_IDS:
            return []
        return [int(x.strip()) for x in self.ADMIN_TELEGRAM_IDS.split(",") if x.strip()]


settings = Settings()

# Ensure uploads directory exists
os.makedirs(settings.UPLOADED_FILES_DIR, exist_ok=True)
