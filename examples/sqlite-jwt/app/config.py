from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DEBUG: bool = False
    CORS_ORIGINS: list[str] = ["http://localhost:3000"]

    DATABASE_URL: str = "sqlite:///./sqlite_jwt.db"

    SECRET_KEY: str = "change-me-before-deploying"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    model_config = {"env_file": ".env"}


settings = Settings()
