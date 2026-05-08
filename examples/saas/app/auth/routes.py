from fastapi import APIRouter
from sqlmodel import select

from app.auth.delivery import (
    send_email_verification_token,
    send_password_reset_token,
)
from app.auth.dependencies import CurrentUser, Superuser, VerifiedUser
from app.auth.models import (
    EmailVerificationToken,
    PasswordResetToken,
    RefreshToken,
    User,
)
from app.auth.schemas import (
    EmailVerificationConfirm,
    EmailVerificationRequest,
    LoginRequest,
    Message,
    PasswordResetConfirm,
    PasswordResetRequest,
    RefreshRequest,
    Token,
    UserCreate,
    UserRead,
)
from app.auth.utils import (
    DUMMY_HASH,
    create_access_token,
    create_refresh_token,
    email_verification_token_expires_at,
    hash_password,
    hash_token,
    is_expired,
    password_reset_token_expires_at,
    refresh_token_expires_at,
    utcnow,
    verify_password,
)
from app.dependencies import SessionDep
from app.errors import BadRequest, Unauthorized

router = APIRouter()


def issue_token_pair(user: User, session: SessionDep) -> Token:
    refresh_token = create_refresh_token()
    session.add(
        RefreshToken(
            user_id=user.id,
            token_hash=hash_token(refresh_token),
            expires_at=refresh_token_expires_at(),
        )
    )
    session.commit()
    return Token(
        access_token=create_access_token(str(user.id)),
        refresh_token=refresh_token,
    )


def get_active_refresh_token(
    refresh_token: str,
    session: SessionDep,
) -> RefreshToken:
    token = session.exec(
        select(RefreshToken).where(
            RefreshToken.token_hash == hash_token(refresh_token),
        )
    ).first()
    if token is None or token.revoked_at is not None:
        raise Unauthorized(detail="Invalid refresh token")
    if is_expired(token.expires_at):
        raise Unauthorized(
            detail="Expired refresh token",
            code="auth.expired_token",
        )
    return token


@router.post("/token", response_model=Token)
async def login(
    data: LoginRequest,
    session: SessionDep,
) -> Token:
    user = session.exec(select(User).where(User.email == data.email)).first()

    if not user:
        verify_password(data.password, DUMMY_HASH)
        raise Unauthorized(detail="Invalid email or password.")

    if not verify_password(data.password, user.hashed_password):
        raise Unauthorized(detail="Invalid email or password.")

    return issue_token_pair(user, session)


@router.post("/register", response_model=UserRead, status_code=201)
async def register(
    data: UserCreate,
    session: SessionDep,
) -> User:
    existing = session.exec(select(User).where(User.email == data.email)).first()
    if existing is not None:
        raise BadRequest(detail="Email already registered", code="users.email_taken")

    user = User(email=data.email, hashed_password=hash_password(data.password))
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


@router.get("/me", response_model=UserRead)
async def me(current_user: CurrentUser) -> User:
    return current_user


@router.post("/refresh", response_model=Token)
async def refresh(data: RefreshRequest, session: SessionDep) -> Token:
    current_token = get_active_refresh_token(data.refresh_token, session)
    user = session.get(User, current_token.user_id)
    if user is None or not user.is_active:
        raise Unauthorized(detail="Invalid refresh token")

    new_refresh_token = create_refresh_token()
    current_token.last_used_at = utcnow()
    replacement = RefreshToken(
        user_id=user.id,
        token_hash=hash_token(new_refresh_token),
        expires_at=refresh_token_expires_at(),
    )
    session.add(replacement)
    session.flush()
    current_token.revoked_at = utcnow()
    current_token.replaced_by_token_id = replacement.id
    session.add(current_token)
    session.commit()

    return Token(
        access_token=create_access_token(str(user.id)),
        refresh_token=new_refresh_token,
    )


@router.post("/logout", response_model=Message)
async def logout(
    data: RefreshRequest,
    current_user: CurrentUser,
    session: SessionDep,
) -> Message:
    token = get_active_refresh_token(data.refresh_token, session)
    if token.user_id != current_user.id:
        raise Unauthorized(detail="Invalid refresh token")
    token.revoked_at = utcnow()
    session.add(token)
    session.commit()
    return Message(detail="Logged out")


@router.post("/revoke-all-sessions", response_model=Message)
async def revoke_all_sessions(
    current_user: CurrentUser,
    session: SessionDep,
) -> Message:
    tokens = session.exec(
        select(RefreshToken).where(RefreshToken.user_id == current_user.id)
    ).all()
    for token in tokens:
        if token.revoked_at is not None:
            continue
        token.revoked_at = utcnow()
        session.add(token)
    session.commit()
    return Message(detail="Sessions revoked")


@router.get("/admin", response_model=Message)
async def admin_only(current_user: Superuser) -> Message:
    return Message(detail=f"Hello, {current_user.email}")


@router.get("/verified", response_model=Message)
async def verified_only(current_user: VerifiedUser) -> Message:
    return Message(detail=f"Verified account: {current_user.email}")


@router.post("/password-reset/request", response_model=Message)
async def request_password_reset(
    data: PasswordResetRequest,
    session: SessionDep,
) -> Message:
    user = session.exec(select(User).where(User.email == data.email)).first()
    if user is not None:
        token = create_refresh_token()
        session.add(
            PasswordResetToken(
                user_id=user.id,
                token_hash=hash_token(token),
                expires_at=password_reset_token_expires_at(),
            )
        )
        session.commit()
        send_password_reset_token(user.email, token)
    return Message(detail="If an account exists, password reset instructions were sent")


@router.post("/password-reset/confirm", response_model=Message)
async def confirm_password_reset(
    data: PasswordResetConfirm,
    session: SessionDep,
) -> Message:
    token = session.exec(
        select(PasswordResetToken).where(
            PasswordResetToken.token_hash == hash_token(data.token)
        )
    ).first()
    if token is None or token.used_at is not None or is_expired(token.expires_at):
        raise BadRequest(detail="Invalid or expired password reset token")

    user = session.get(User, token.user_id)
    if user is None:
        raise BadRequest(detail="Invalid or expired password reset token")

    user.hashed_password = hash_password(data.new_password)
    token.used_at = utcnow()
    session.add(user)
    session.add(token)
    session.commit()
    return Message(detail="Password reset")


@router.post("/email-verification/request", response_model=Message)
async def request_email_verification(
    data: EmailVerificationRequest,
    session: SessionDep,
) -> Message:
    user = session.exec(select(User).where(User.email == data.email)).first()
    if user is not None and not user.is_verified:
        token = create_refresh_token()
        session.add(
            EmailVerificationToken(
                user_id=user.id,
                token_hash=hash_token(token),
                expires_at=email_verification_token_expires_at(),
            )
        )
        session.commit()
        send_email_verification_token(user.email, token)
    return Message(detail="If an account exists, verification instructions were sent")


@router.post("/email-verification/confirm", response_model=Message)
async def confirm_email_verification(
    data: EmailVerificationConfirm,
    session: SessionDep,
) -> Message:
    token = session.exec(
        select(EmailVerificationToken).where(
            EmailVerificationToken.token_hash == hash_token(data.token)
        )
    ).first()
    if token is None or token.used_at is not None or is_expired(token.expires_at):
        raise BadRequest(detail="Invalid or expired email verification token")

    user = session.get(User, token.user_id)
    if user is None:
        raise BadRequest(detail="Invalid or expired email verification token")

    user.is_verified = True
    token.used_at = utcnow()
    session.add(user)
    session.add(token)
    session.commit()
    return Message(detail="Email verified")
