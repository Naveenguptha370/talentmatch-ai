from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.api.deps import require_roles
from app.api.jobs import _serialize_job
from app.database.session import get_db
from app.models.job import Job
from app.models.system import ActivityLog
from app.models.user import User
from app.schemas.admin import AdminJobModerationUpdate, AdminUserUpdate
from app.schemas.auth import UserOut
from app.schemas.common import MessageResponse
from app.schemas.job import JobOut
from app.schemas.notification import ActivityLogOut
from app.services.activity_service import log_activity

router = APIRouter(prefix="/admin", tags=["Administration"])


@router.get("/users", response_model=List[UserOut])
def list_users(
    role: Optional[str] = Query(default=None),
    q: Optional[str] = Query(default=None),
    _admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    stmt = select(User).options(joinedload(User.profile), joinedload(User.recruiter_record))
    if role:
        stmt = stmt.where(User.role == role)
    if q:
        term = f"%{q.strip()}%"
        stmt = stmt.where((User.email.ilike(term)) | (User.full_name.ilike(term)))
    users = db.scalars(stmt.order_by(User.created_at.desc())).unique().all()
    return [UserOut.model_validate(u) for u in users]


@router.put("/users/{user_id}", response_model=UserOut)
def update_user(
    user_id: int,
    payload: AdminUserUpdate,
    admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    user = db.scalar(
        select(User)
        .options(joinedload(User.profile), joinedload(User.recruiter_record))
        .where(User.id == user_id)
    )
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")
    if user.id == admin.id and payload.is_active is False:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot deactivate your own admin account.")

    if payload.is_active is not None:
        user.is_active = payload.is_active
    if payload.role is not None:
        user.role = payload.role
    if payload.is_verified is not None:
        user.is_verified = payload.is_verified

    log_activity(
        db,
        "admin.user_update",
        user_id=admin.id,
        entity_type="user",
        entity_id=user.id,
        details=payload.model_dump(exclude_none=True),
    )
    db.commit()
    db.refresh(user)
    return UserOut.model_validate(user)


@router.get("/jobs", response_model=List[JobOut])
def list_all_jobs(
    admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    jobs = db.scalars(select(Job).options(joinedload(Job.skills)).order_by(Job.posted_date.desc())).unique().all()
    return [_serialize_job(j, db, admin) for j in jobs]


@router.put("/jobs/{job_id}/moderate", response_model=MessageResponse)
def moderate_job(
    job_id: int,
    payload: AdminJobModerationUpdate,
    admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    job = db.get(Job, job_id)
    if not job:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found.")
    job.is_active = payload.is_active
    log_activity(
        db,
        "admin.job_moderate",
        user_id=admin.id,
        entity_type="job",
        entity_id=job.id,
        details={"is_active": payload.is_active},
    )
    db.commit()
    return MessageResponse(message=f"Job {'activated' if payload.is_active else 'deactivated'}.")


@router.get("/activity-logs", response_model=List[ActivityLogOut])
def list_activity_logs(
    limit: int = Query(default=50, ge=1, le=200),
    _admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    logs = (
        db.scalars(
            select(ActivityLog)
            .options(joinedload(ActivityLog.user))
            .order_by(ActivityLog.created_at.desc())
            .limit(limit)
        )
        .unique()
        .all()
    )
    return [
        ActivityLogOut(
            id=lg.id,
            user_id=lg.user_id,
            user_email=lg.user.email if lg.user else None,
            action=lg.action,
            entity_type=lg.entity_type,
            entity_id=lg.entity_id,
            details=lg.details or {},
            created_at=lg.created_at,
        )
        for lg in logs
    ]
