from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DEBUG: bool = False
    CORS_ORIGINS: list[str] = ["http://localhost:3000"]

    DATABASE_URL: str = "sqlite:///./sqlite.db"

    model_config = {"env_file": ".env"}


settings = Settings()
