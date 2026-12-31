from fastapi import APIRouter, Cookie, Depends, HTTPException, Request, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.api.deps import get_current_user
from app.core.config import settings
from app.core.rate_limit import client_ip, rate_limiter
from app.database.session import get_db
from app.models.user import User
from app.schemas.auth import (
    ForgotPasswordRequest,
    ForgotPasswordResponse,
    LoginRequest,
    RegisterRequest,
    ResetPasswordRequest,
    TokenResponse,
    UserOut,
)
from app.schemas.common import MessageResponse
from app.services.activity_service import log_activity
from app.services.auth_service import (
    authenticate_user,
    create_password_reset,
    issue_token_pair,
    register_user,
    reset_password_with_token,
    revoke_refresh_token,
    rotate_refresh_token,
)

router = APIRouter(prefix="/auth", tags=["Authentication"])


def _set_refresh_cookie(response: Response, raw_refresh: str) -> None:
    response.set_cookie(
        key=settings.REFRESH_COOKIE_NAME,
        value=raw_refresh,
        httponly=True,
        secure=settings.COOKIE_SECURE,
        samesite=settings.COOKIE_SAMESITE,
        max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 86400,
        path=f"{settings.API_V1_PREFIX}/auth",
    )


def _clear_refresh_cookie(response: Response) -> None:
    response.delete_cookie(
        key=settings.REFRESH_COOKIE_NAME,
        path=f"{settings.API_V1_PREFIX}/auth",
    )


def _load_user_full(db: Session, user_id: int) -> User:
    return db.scalar(
        select(User)
        .options(joinedload(User.profile), joinedload(User.recruiter_record))
        .where(User.id == user_id)
    )


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(
    payload: RegisterRequest,
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
):
    rate_limiter.check(f"auth:{client_ip(request)}", settings.RATE_LIMIT_AUTH_PER_MINUTE)
    user = register_user(db, payload, ip=client_ip(request))
    access_token, raw_refresh, expires_in = issue_token_pair(
        db, user, user_agent=request.headers.get("user-agent")
    )
    _set_refresh_cookie(response, raw_refresh)
    user = _load_user_full(db, user.id)
    return TokenResponse(access_token=access_token, expires_in=expires_in, user=UserOut.model_validate(user))


@router.post("/login", response_model=TokenResponse)
def login(
    payload: LoginRequest,
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
):
    rate_limiter.check(f"auth:{client_ip(request)}", settings.RATE_LIMIT_AUTH_PER_MINUTE)
    user = authenticate_user(db, payload.email, payload.password)
    access_token, raw_refresh, expires_in = issue_token_pair(
        db, user, user_agent=request.headers.get("user-agent")
    )
    log_activity(db, "user.login", user_id=user.id, entity_type="user", entity_id=user.id, ip_address=client_ip(request))
    db.commit()
    _set_refresh_cookie(response, raw_refresh)
    user = _load_user_full(db, user.id)
    return TokenResponse(access_token=access_token, expires_in=expires_in, user=UserOut.model_validate(user))


@router.post("/refresh", response_model=TokenResponse)
def refresh_token(
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
    tm_refresh_token: str | None = Cookie(default=None, alias=settings.REFRESH_COOKIE_NAME),
):
    if not tm_refresh_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="No refresh token cookie present.",
        )
    user, access_token, new_raw_refresh, expires_in = rotate_refresh_token(
        db, tm_refresh_token, user_agent=request.headers.get("user-agent")
    )
    _set_refresh_cookie(response, new_raw_refresh)
    user = _load_user_full(db, user.id)
    return TokenResponse(access_token=access_token, expires_in=expires_in, user=UserOut.model_validate(user))


@router.post("/logout", response_model=MessageResponse)
def logout(
    response: Response,
    db: Session = Depends(get_db),
    tm_refresh_token: str | None = Cookie(default=None, alias=settings.REFRESH_COOKIE_NAME),
):
    revoke_refresh_token(db, tm_refresh_token)
    _clear_refresh_cookie(response)
    return MessageResponse(message="Logged out successfully.")


@router.get("/me", response_model=UserOut)
def get_me(current_user: User = Depends(get_current_user)):
    return UserOut.model_validate(current_user)


@router.post("/forgot-password", response_model=ForgotPasswordResponse)
def forgot_password(
    payload: ForgotPasswordRequest,
    request: Request,
    db: Session = Depends(get_db),
):
    rate_limiter.check(f"auth:{client_ip(request)}", settings.RATE_LIMIT_AUTH_PER_MINUTE)
    raw_token = create_password_reset(db, payload.email)
    # In development only, expose reset token for testing/demo without SMTP server.
    dev_token = raw_token if settings.ENVIRONMENT.lower() in {"development", "test"} else None
    return ForgotPasswordResponse(
        message="If an account matches that email, a password reset link has been generated.",
        dev_reset_token=dev_token,
    )


@router.post("/reset-password", response_model=MessageResponse)
def reset_password(
    payload: ResetPasswordRequest,
    request: Request,
    db: Session = Depends(get_db),
):
    rate_limiter.check(f"auth:{client_ip(request)}", settings.RATE_LIMIT_AUTH_PER_MINUTE)
    reset_password_with_token(db, payload.token, payload.new_password)
    return MessageResponse(message="Password has been reset successfully. You can now sign in.")
