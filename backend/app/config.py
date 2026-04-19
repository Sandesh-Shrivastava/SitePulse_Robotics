from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # App
    APP_NAME: str = "SitePulse Robotics API"
    VERSION: str = "1.0.0"
    DEBUG: bool = True

    # Database
    DATABASE_URL: str = "postgresql+asyncpg://robosite:robosite@db:5432/robosite"

    # Redis
    REDIS_URL: str = "redis://redis:6379/0"

    # JWT
    SECRET_KEY: str = "change-me-in-production-use-a-long-random-string"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24 hours

    # Telemetry
    TELEMETRY_CHANNEL: str = "robosite:telemetry"
    COMMAND_CHANNEL_PREFIX: str = "robosite:command:"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
