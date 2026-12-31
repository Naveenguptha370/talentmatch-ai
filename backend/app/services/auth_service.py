from datetime import datetime, timedelta, timezone
from typing import Optional, Tuple
from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import (
    create_access_token,
    generate_opaque_token,
    hash_password,
    hash_token,
    verify_password,
)
from app.models.auth import PasswordResetToken, RefreshToken
from app.models.user import Recruiter, User, UserProfile
from app.schemas.auth import RegisterRequest
from app.services.activity_service import log_activity
from app.services.notification_service import create_notification


def register_user(db: Session, data: RegisterRequest, ip: Optional[str] = None) -> User:
    existing = db.scalar(select(User).where(User.email == data.email.lower()))
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        )

    user = User(
        email=data.email.lower(),
        hashed_password=hash_password(data.password),
        full_name=data.full_name.strip(),
        role=data.role,
        is_active=True,
        is_verified=False,
    )
    db.add(user)
    db.flush()

    db.add(UserProfile(user_id=user.id, theme_preference="light"))

    if data.role == "recruiter":
        company_name = (data.company_name or "").strip() or f"{user.full_name}'s Company"
        db.add(
            Recruiter(
                user_id=user.id,
                company_name=company_name,
                company_website=data.company_website,
                is_verified=True,
            )
        )

    create_notification(
        db,
        user_id=user.id,
        title="Welcome to TalentMatch AI",
        message="Complete your profile and upload a resume or post your first role to get started.",
        notification_type="system",
        link="/profile",
    )
    log_activity(db, "user.register", user_id=user.id, entity_type="user", entity_id=user.id, ip_address=ip)
    db.commit()
    db.refresh(user)
    return user


def authenticate_user(db: Session, email: str, password: str) -> User:
    user = db.scalar(select(User).where(User.email == email.lower()))
    if not user or not verify_password(password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This account has been deactivated. Contact an administrator.",
        )
    return user


def issue_token_pair(
    db: Session, user: User, user_agent: Optional[str] = None
) -> Tuple[str, str, int]:
    access_token = create_access_token(subject=user.id, role=user.role)
    raw_refresh = generate_opaque_token(48)
    expires_at = datetime.now(timezone.utc) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)

    db.add(
        RefreshToken(
            user_id=user.id,
            token_hash=hash_token(raw_refresh),
            expires_at=expires_at,
            revoked=False,
            user_agent=(user_agent or "")[:280],
        )
    )
    db.commit()
    return access_token, raw_refresh, settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60


def rotate_refresh_token(
    db: Session, raw_refresh_token: str, user_agent: Optional[str] = None
) -> Tuple[User, str, str, int]:
    token_hash = hash_token(raw_refresh_token)
    record = db.scalar(select(RefreshToken).where(RefreshToken.token_hash == token_hash))
    now = datetime.now(timezone.utc)

    if not record or record.revoked:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or revoked refresh token.",
        )

    exp = record.expires_at
    if exp.tzinfo is None:
        exp = exp.replace(tzinfo=timezone.utc)
    if exp < now:
        record.revoked = True
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token expired. Please sign in again.",
        )

    user = db.get(User, record.user_id)
    if not user or not user.is_active:
        record.revoked = True
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Account is no longer active.",
        )

    # Rotate: revoke old token and issue new pair
    record.revoked = True
    access_token = create_access_token(subject=user.id, role=user.role)
    new_raw_refresh = generate_opaque_token(48)
    new_expires_at = now + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    db.add(
        RefreshToken(
            user_id=user.id,
            token_hash=hash_token(new_raw_refresh),
            expires_at=new_expires_at,
            revoked=False,
            user_agent=(user_agent or "")[:280],
        )
    )
    db.commit()
    return user, access_token, new_raw_refresh, settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60


def revoke_refresh_token(db: Session, raw_refresh_token: Optional[str]) -> None:
    if not raw_refresh_token:
        return
    token_hash = hash_token(raw_refresh_token)
    record = db.scalar(select(RefreshToken).where(RefreshToken.token_hash == token_hash))
    if record and not record.revoked:
        record.revoked = True
        db.commit()


def create_password_reset(db: Session, email: str) -> Optional[str]:
    user = db.scalar(select(User).where(User.email == email.lower()))
    if not user or not user.is_active:
        return None
    raw_token = generate_opaque_token(32)
    expires_at = datetime.now(timezone.utc) + timedelta(minutes=settings.RESET_TOKEN_EXPIRE_MINUTES)
    db.add(
        PasswordResetToken(
            user_id=user.id,
            token_hash=hash_token(raw_token),
            expires_at=expires_at,
            used=False,
        )
    )
    log_activity(db, "auth.password_reset_requested", user_id=user.id, entity_type="user", entity_id=user.id)
    db.commit()
    return raw_token


def reset_password_with_token(db: Session, raw_token: str, new_password: str) -> None:
    token_hash = hash_token(raw_token)
    record = db.scalar(select(PasswordResetToken).where(PasswordResetToken.token_hash == token_hash))
    now = datetime.now(timezone.utc)
    if not record or record.used:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or already used password reset token.",
        )
    exp = record.expires_at
    if exp.tzinfo is None:
        exp = exp.replace(tzinfo=timezone.utc)
    if exp < now:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password reset token has expired.",
        )

    user = db.get(User, record.user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")

    user.hashed_password = hash_password(new_password)
    record.used = True
    # Revoke existing refresh tokens on password change
    active_tokens = db.scalars(
        select(RefreshToken).where(RefreshToken.user_id == user.id, RefreshToken.revoked == False)
    ).all()
    for rt in active_tokens:
        rt.revoked = True
    log_activity(db, "auth.password_reset_completed", user_id=user.id, entity_type="user", entity_id=user.id)
    db.commit()
