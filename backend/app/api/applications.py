from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.api.deps import get_current_user
from app.database.session import get_db
from app.models.application import Application
from app.models.job import Job
from app.models.resume import Resume
from app.models.user import Recruiter, User
from app.schemas.application import ApplicationCreate, ApplicationOut, ApplicationStatusUpdate
from app.services.activity_service import log_activity
from app.services.matching_service import compute_and_store_match
from app.services.notification_service import create_notification

router = APIRouter(prefix="/applications", tags=["Applications"])


def _serialize_app(app: Application) -> ApplicationOut:
    skills = []
    res_score = None
    if app.resume:
        skills = [s.skill_name for s in app.resume.extracted_skills[:12]]
        res_score = app.resume.analysis.overall_score if app.resume.analysis else None
    return ApplicationOut(
        id=app.id,
        job_id=app.job_id,
        candidate_id=app.candidate_id,
        resume_id=app.resume_id,
        status=app.status,
        match_score=app.match_score,
        cover_letter=app.cover_letter,
        recruiter_notes=app.recruiter_notes,
        applied_at=app.applied_at,
        updated_at=app.updated_at,
        job_title=app.job.title if app.job else None,
        company=app.job.company if app.job else None,
        location=app.job.location if app.job else None,
        candidate_name=app.candidate.full_name if app.candidate else None,
        candidate_email=app.candidate.email if app.candidate else None,
        candidate_headline=app.candidate.profile.headline if app.candidate and app.candidate.profile else None,
        candidate_skills=skills,
        resume_score=res_score,
    )


@router.post("", response_model=ApplicationOut, status_code=status.HTTP_201_CREATED)
def apply_to_job(
    payload: ApplicationCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if current_user.role not in {"candidate", "admin"}:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only candidates can submit job applications.",
        )

    job = db.scalar(
        select(Job).options(joinedload(Job.skills), joinedload(Job.recruiter)).where(Job.id == payload.job_id)
    )
    if not job or not job.is_active:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Active job posting not found.")

    dup = db.scalar(
        select(Application).where(
            Application.job_id == job.id, Application.candidate_id == current_user.id
        )
    )
    if dup:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="You have already applied to this position.",
        )

    resume = None
    match_score = None
    if payload.resume_id is not None:
        resume = db.scalar(
            select(Resume)
            .options(joinedload(Resume.extracted_skills), joinedload(Resume.analysis))
            .where(Resume.id == payload.resume_id, Resume.user_id == current_user.id)
        )
        if not resume:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Selected resume not found.")
    else:
        resume = db.scalar(
            select(Resume)
            .options(joinedload(Resume.extracted_skills), joinedload(Resume.analysis))
            .where(Resume.user_id == current_user.id)
            .order_by(Resume.is_primary.desc(), Resume.created_at.desc())
        )

    if resume:
        match = compute_and_store_match(db, resume, job, current_user)
        match_score = match.overall_score

    application = Application(
        job_id=job.id,
        candidate_id=current_user.id,
        resume_id=resume.id if resume else None,
        status="applied",
        match_score=match_score,
        cover_letter=payload.cover_letter,
    )
    db.add(application)
    db.flush()

    create_notification(
        db,
        user_id=current_user.id,
        title="Application submitted",
        message=f"You applied for {job.title} at {job.company}.",
        notification_type="application",
        link="/applications",
    )
    if job.recruiter:
        create_notification(
            db,
            user_id=job.recruiter.user_id,
            title="New candidate application",
            message=f"{current_user.full_name} applied to {job.title}"
            + (f" ({match_score}% match)." if match_score is not None else "."),
            notification_type="recruiter",
            link="/recruiter/candidates",
        )
    log_activity(
        db,
        "application.create",
        user_id=current_user.id,
        entity_type="application",
        entity_id=application.id,
        details={"job_id": job.id, "job_title": job.title, "match_score": match_score},
    )
    db.commit()

    loaded = db.scalar(
        select(Application)
        .options(
            joinedload(Application.job),
            joinedload(Application.candidate).joinedload(User.profile),
            joinedload(Application.resume).joinedload(Resume.extracted_skills),
            joinedload(Application.resume).joinedload(Resume.analysis),
        )
        .where(Application.id == application.id)
    )
    return _serialize_app(loaded)


@router.get("", response_model=List[ApplicationOut])
def list_applications(
    job_id: Optional[int] = Query(default=None),
    status_filter: Optional[str] = Query(default=None, alias="status"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    stmt = select(Application).options(
        joinedload(Application.job),
        joinedload(Application.candidate).joinedload(User.profile),
        joinedload(Application.resume).joinedload(Resume.extracted_skills),
        joinedload(Application.resume).joinedload(Resume.analysis),
    )

    if current_user.role == "candidate":
        stmt = stmt.where(Application.candidate_id == current_user.id)
    elif current_user.role == "recruiter":
        rec = db.scalar(select(Recruiter).where(Recruiter.user_id == current_user.id))
        if not rec:
            return []
        rec_job_ids = db.scalars(select(Job.id).where(Job.recruiter_id == rec.id)).all()
        if not rec_job_ids:
            return []
        stmt = stmt.where(Application.job_id.in_(rec_job_ids))

    if job_id is not None:
        stmt = stmt.where(Application.job_id == job_id)
    if status_filter:
        stmt = stmt.where(Application.status == status_filter)

    stmt = stmt.order_by(Application.applied_at.desc())
    apps = db.scalars(stmt).unique().all()
    return [_serialize_app(a) for a in apps]


@router.put("/{application_id}/status", response_model=ApplicationOut)
def update_application_status(
    application_id: int,
    payload: ApplicationStatusUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    application = db.scalar(
        select(Application)
        .options(
            joinedload(Application.job).joinedload(Job.recruiter),
            joinedload(Application.candidate).joinedload(User.profile),
            joinedload(Application.resume).joinedload(Resume.extracted_skills),
            joinedload(Application.resume).joinedload(Resume.analysis),
        )
        .where(Application.id == application_id)
    )
    if not application:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Application not found.")

    if current_user.role == "candidate":
        if application.candidate_id != current_user.id or payload.status != "withdrawn":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Candidates may only withdraw their own applications.",
            )
    elif current_user.role == "recruiter":
        rec = db.scalar(select(Recruiter).where(Recruiter.user_id == current_user.id))
        if not rec or not application.job or application.job.recruiter_id != rec.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only update applications for your own job listings.",
            )

    application.status = payload.status
    if payload.recruiter_notes is not None and current_user.role in {"recruiter", "admin"}:
        application.recruiter_notes = payload.recruiter_notes

    if current_user.role in {"recruiter", "admin"}:
        label = payload.status.replace("_", " ").title()
        create_notification(
            db,
            user_id=application.candidate_id,
            title=f"Application status updated: {label}",
            message=f"Your application for {application.job.title} at {application.job.company} is now '{label}'.",
            notification_type="application",
            link="/applications",
        )

    log_activity(
        db,
        "application.status_update",
        user_id=current_user.id,
        entity_type="application",
        entity_id=application.id,
        details={"status": payload.status},
    )
    db.commit()
    db.refresh(application)
    return _serialize_app(application)
