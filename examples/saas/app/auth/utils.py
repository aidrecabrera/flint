from datetime import UTC, datetime, timedelta
from hashlib import sha256
from secrets import token_urlsafe

import jwt
from pwdlib import PasswordHash

from app.config import settings

password_hash = PasswordHash.recommended()

# Prevents timing-based username enumeration on failed logins.
DUMMY_HASH = password_hash.hash("dummy-password-for-timing-safety")


def hash_password(password: str) -> str:
    return password_hash.hash(password)


def verify_password(plain: str, hashed: str) -> bool:
    return password_hash.verify(plain, hashed)


def create_access_token(subject: str) -> str:
    expire = datetime.now(UTC) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    return jwt.encode(
        {"sub": subject, "exp": expire},
        settings.SECRET_KEY,
        algorithm="HS256",
    )


class TokenDecodeError(Exception):
    def __init__(self, detail: str, code: str = "auth.invalid_credentials") -> None:
        self.detail = detail
        self.code = code


def decode_access_token(token: str) -> str:
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
        subject = payload.get("sub")
        if not isinstance(subject, str):
            raise TokenDecodeError("Invalid token")
        return subject
    except jwt.ExpiredSignatureError as exc:
        raise TokenDecodeError("Expired token", code="auth.expired_token") from exc
    except jwt.PyJWTError as exc:
        raise TokenDecodeError("Invalid token") from exc


def create_refresh_token() -> str:
    return token_urlsafe(48)


def hash_token(token: str) -> str:
    return sha256(token.encode("utf-8")).hexdigest()


def refresh_token_expires_at() -> datetime:
    return datetime.now(UTC) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)


def password_reset_token_expires_at() -> datetime:
    return datetime.now(UTC) + timedelta(
        minutes=settings.PASSWORD_RESET_TOKEN_EXPIRE_MINUTES
    )


def email_verification_token_expires_at() -> datetime:
    return datetime.now(UTC) + timedelta(
        hours=settings.EMAIL_VERIFICATION_TOKEN_EXPIRE_HOURS
    )


def is_expired(expires_at: datetime) -> bool:
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=UTC)
    return expires_at <= utcnow()


def utcnow() -> datetime:
    return datetime.now(UTC)
