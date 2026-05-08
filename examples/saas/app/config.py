from typing import Any, Literal

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_NAME: str = "Saas"
    APP_ENV: Literal["local", "test", "production"] = "local"
    DEBUG: bool = False
    API_V1_PREFIX: str = "/api/v1"
    BACKEND_CORS_ORIGINS: list[str] = ["http://localhost:3000"]
    LOG_LEVEL: str = "INFO"
    COOKIE_SECURE: bool = False
    COOKIE_SAMESITE: Literal["lax", "strict", "none"] = "lax"

    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/saas"

    SECRET_KEY: str = "change-me-before-deploying-use-a-real-secret"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 30
    PASSWORD_RESET_TOKEN_EXPIRE_MINUTES: int = 60
    EMAIL_VERIFICATION_TOKEN_EXPIRE_HOURS: int = 24

    model_config = {"env_file": ".env"}

    def model_post_init(self, __context: Any) -> None:
        if self.APP_ENV != "production":
            return

        errors: list[str] = []
        if self.DEBUG:
            errors.append("DEBUG must be false in production")
        if "*" in self.BACKEND_CORS_ORIGINS:
            errors.append(
                "BACKEND_CORS_ORIGINS must not allow every origin in production"
            )
        if not self.COOKIE_SECURE:
            errors.append("COOKIE_SECURE must be true in production")
        if self.COOKIE_SAMESITE == "none" and not self.COOKIE_SECURE:
            errors.append("COOKIE_SAMESITE=none requires COOKIE_SECURE=true")

        if "localhost" in self.DATABASE_URL or "127.0.0.1" in self.DATABASE_URL:
            errors.append("DATABASE_URL must not point at localhost in production")

        if self.SECRET_KEY in {
            "change-me-before-deploying-use-a-real-secret",
            "change-me-before-deploying",
            "changeme",
        }:
            errors.append("SECRET_KEY must be changed before production")

        if errors:
            message = "Unsafe production settings: " + "; ".join(errors)
            raise ValueError(message)


settings = Settings()
