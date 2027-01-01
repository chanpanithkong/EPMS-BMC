from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    APP_NAME: str = "EPMS-BMC Electronics & Phone Shop POS"
    APP_ENV: str = "development"
    DEBUG: bool = False
    SECRET_KEY: str = "epms-bmc-dev-jwt-secret-key-change-in-production-32chars"
    ENCRYPTION_KEY: str = "epms-bmc-fernet-key-change-in-production-32chars"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_DAYS: int = 14
    MAX_FAILED_LOGIN_ATTEMPTS: int = 5
    LOCKOUT_MINUTES: int = 15

    DATABASE_URL: str = "postgresql+asyncpg://epms_user:epms_pass@postgres:5432/epms_db"
    SYNC_DATABASE_URL: str = "postgresql://epms_user:epms_pass@postgres:5432/epms_db"
    REDIS_URL: str = "redis://redis:6379/0"

    MINIO_ENDPOINT: str = "minio:9000"
    MINIO_PUBLIC_ENDPOINT: str = "localhost:9000"
    MINIO_ACCESS_KEY: str = "epmsminio"
    MINIO_SECRET_KEY: str = "epmsminio123"
    MINIO_BUCKET: str = "epms-evidence"
    MINIO_USE_SSL: bool = False

    DEFAULT_TIMEZONE: str = "Asia/Phnom_Penh"
    BASE_CURRENCY: str = "USD"
    SECONDARY_CURRENCY: str = "KHR"
    DEFAULT_FX_USD_KHR: float = 4100.0
    DEFAULT_TAX_RATE: float = 0.0
    BACKUP_DIR: str = "/backups"

    # Payment Provider / Bakong KHQR Adapter (INT-02 / SEC-17)
    BAKONG_MERCHANT_ID: str = "EPMS_KH_MERCHANT"
    BAKONG_WEBHOOK_SECRET: str = "epms-khqr-webhook-secret-change-in-prod"
    BAKONG_MODE: str = "SANDBOX"  # SANDBOX | LIVE


@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
