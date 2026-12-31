from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, joinedload

from app.api.deps import get_current_user, get_optional_user, require_roles
from app.database.session import get_db
from app.models.application import Application
from app.models.job import Job, JobSkill, SavedJob
from app.models.user import Recruiter, User
from app.schemas.common import MessageResponse
from app.schemas.job import JobCreate, JobOut, JobUpdate
from app.services.activity_service import log_activity

router = APIRouter(prefix="/jobs", tags=["Jobs"])


def _serialize_job(job: Job, db: Session, user: Optional[User] = None) -> JobOut:
    app_count = db.scalar(select(func.count(Application.id)).where(Application.job_id == job.id)) or 0
    is_saved = False
    has_applied = False
    if user:
        is_saved = (
            db.scalar(
                select(SavedJob.id).where(SavedJob.user_id == user.id, SavedJob.job_id == job.id)
            )
            is not None
        )
        has_applied = (
            db.scalar(
                select(Application.id).where(
                    Application.candidate_id == user.id, Application.job_id == job.id
                )
            )
            is not None
        )
    data = JobOut.model_validate(job)
    data.application_count = app_count
    data.is_saved = is_saved
    data.has_applied = has_applied
    return data


def _get_or_create_recruiter(db: Session, user: User) -> Recruiter:
    rec = db.scalar(select(Recruiter).where(Recruiter.user_id == user.id))
    if not rec:
        rec = Recruiter(user_id=user.id, company_name=f"{user.full_name}'s Organization", is_verified=True)
        db.add(rec)
        db.flush()
    return rec


@router.get("", response_model=List[JobOut])
def list_jobs(
    q: Optional[str] = Query(default=None, description="Search title, company, description"),
    location: Optional[str] = Query(default=None),
    employment_type: Optional[str] = Query(default=None),
    min_salary: Optional[int] = Query(default=None, ge=0),
    max_experience: Optional[float] = Query(default=None, ge=0),
    remote_only: bool = Query(default=False),
    mine: bool = Query(default=False, description="Recruiter: list only own jobs"),
    include_inactive: bool = Query(default=False),
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    stmt = select(Job).options(joinedload(Job.skills))
    if not (include_inactive and current_user and current_user.role in {"recruiter", "admin"}):
        stmt = stmt.where(Job.is_active == True)

    if mine and current_user and current_user.role == "recruiter":
        rec = db.scalar(select(Recruiter).where(Recruiter.user_id == current_user.id))
        if not rec:
            return []
        stmt = stmt.where(Job.recruiter_id == rec.id)

    if q:
        term = f"%{q.strip()}%"
        stmt = stmt.where(
            or_(Job.title.ilike(term), Job.company.ilike(term), Job.description.ilike(term))
        )
    if location:
        stmt = stmt.where(Job.location.ilike(f"%{location.strip()}%"))
    if employment_type:
        stmt = stmt.where(Job.employment_type == employment_type)
    if min_salary is not None:
        stmt = stmt.where(or_(Job.salary_max >= min_salary, Job.salary_min >= min_salary))
    if max_experience is not None:
        stmt = stmt.where(Job.experience_min <= max_experience)
    if remote_only:
        stmt = stmt.where(Job.is_remote == True)

    stmt = stmt.order_by(Job.posted_date.desc())
    jobs = db.scalars(stmt).unique().all()
    return [_serialize_job(j, db, current_user) for j in jobs]


@router.get("/saved", response_model=List[JobOut])
def list_saved_jobs(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    saved_ids = db.scalars(select(SavedJob.job_id).where(SavedJob.user_id == current_user.id)).all()
    if not saved_ids:
        return []
    jobs = (
        db.scalars(select(Job).options(joinedload(Job.skills)).where(Job.id.in_(saved_ids)))
        .unique()
        .all()
    )
    return [_serialize_job(j, db, current_user) for j in jobs]


@router.post("", response_model=JobOut, status_code=status.HTTP_201_CREATED)
def create_job(
    payload: JobCreate,
    current_user: User = Depends(require_roles("recruiter", "admin")),
    db: Session = Depends(get_db),
):
    rec = _get_or_create_recruiter(db, current_user)
    job = Job(
        recruiter_id=rec.id,
        title=payload.title.strip(),
        company=payload.company.strip(),
        description=payload.description.strip(),
        requirements=payload.requirements,
        location=payload.location.strip(),
        is_remote=payload.is_remote,
        employment_type=payload.employment_type,
        experience_min=payload.experience_min,
        experience_max=max(payload.experience_min, payload.experience_max),
        salary_min=payload.salary_min,
        salary_max=payload.salary_max,
        currency=payload.currency,
        application_deadline=payload.application_deadline,
        is_active=True,
    )
    db.add(job)
    db.flush()

    seen = set()
    for sk in payload.skills:
        clean = sk.skill_name.strip()
        if clean.lower() not in seen:
            seen.add(clean.lower())
            db.add(
                JobSkill(
                    job_id=job.id,
                    skill_name=clean,
                    is_required=sk.is_required,
                    weight=sk.weight,
                )
            )

    log_activity(
        db,
        "job.create",
        user_id=current_user.id,
        entity_type="job",
        entity_id=job.id,
        details={"title": job.title, "company": job.company},
    )
    db.commit()
    job = db.scalar(select(Job).options(joinedload(Job.skills)).where(Job.id == job.id))
    return _serialize_job(job, db, current_user)


@router.get("/{job_id}", response_model=JobOut)
def get_job(
    job_id: int,
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    job = db.scalar(select(Job).options(joinedload(Job.skills)).where(Job.id == job_id))
    if not job:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found.")
    return _serialize_job(job, db, current_user)


@router.put("/{job_id}", response_model=JobOut)
def update_job(
    job_id: int,
    payload: JobUpdate,
    current_user: User = Depends(require_roles("recruiter", "admin")),
    db: Session = Depends(get_db),
):
    job = db.scalar(select(Job).options(joinedload(Job.skills)).where(Job.id == job_id))
    if not job:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found.")
    if current_user.role != "admin":
        rec = db.scalar(select(Recruiter).where(Recruiter.user_id == current_user.id))
        if not rec or job.recruiter_id != rec.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Cannot edit another recruiter's job.")

    for field in [
        "title", "company", "description", "requirements", "location", "is_remote",
        "employment_type", "experience_min", "experience_max", "salary_min",
        "salary_max", "currency", "is_active", "application_deadline",
    ]:
        val = getattr(payload, field)
        if val is not None:
            setattr(job, field, val)

    if payload.skills is not None:
        for old in list(job.skills):
            db.delete(old)
        db.flush()
        seen = set()
        for sk in payload.skills:
            clean = sk.skill_name.strip()
            if clean.lower() not in seen:
                seen.add(clean.lower())
                db.add(
                    JobSkill(
                        job_id=job.id,
                        skill_name=clean,
                        is_required=sk.is_required,
                        weight=sk.weight,
                    )
                )

    log_activity(db, "job.update", user_id=current_user.id, entity_type="job", entity_id=job.id)
    db.commit()
    job = db.scalar(select(Job).options(joinedload(Job.skills)).where(Job.id == job.id))
    return _serialize_job(job, db, current_user)


@router.delete("/{job_id}", response_model=MessageResponse)
def delete_job(
    job_id: int,
    current_user: User = Depends(require_roles("recruiter", "admin")),
    db: Session = Depends(get_db),
):
    job = db.get(Job, job_id)
    if not job:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found.")
    if current_user.role != "admin":
        rec = db.scalar(select(Recruiter).where(Recruiter.user_id == current_user.id))
        if not rec or job.recruiter_id != rec.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Cannot delete another recruiter's job.")
    db.delete(job)
    log_activity(db, "job.delete", user_id=current_user.id, entity_type="job", entity_id=job_id)
    db.commit()
    return MessageResponse(message="Job deleted successfully.")


@router.post("/{job_id}/save", response_model=MessageResponse)
def toggle_save_job(
    job_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    job = db.get(Job, job_id)
    if not job:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found.")
    existing = db.scalar(
        select(SavedJob).where(SavedJob.user_id == current_user.id, SavedJob.job_id == job_id)
    )
    if existing:
        db.delete(existing)
        db.commit()
        return MessageResponse(message="Job removed from saved list.")
    db.add(SavedJob(user_id=current_user.id, job_id=job_id))
    db.commit()
    return MessageResponse(message="Job saved successfully.")
