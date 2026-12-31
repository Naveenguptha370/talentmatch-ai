from datetime import datetime, timezone
from typing import List, Optional
from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.ai.matcher import compute_job_match
from app.models.job import Job, JobMatch
from app.models.resume import Resume
from app.models.user import User
from app.services.activity_service import log_activity


def get_candidate_resume(db: Session, user: User, resume_id: Optional[int] = None) -> Resume:
    if resume_id is not None:
        resume = db.scalar(
            select(Resume)
            .options(joinedload(Resume.extracted_skills), joinedload(Resume.analysis))
            .where(Resume.id == resume_id, Resume.user_id == user.id)
        )
        if not resume:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resume not found.")
        return resume

    resume = db.scalar(
        select(Resume)
        .options(joinedload(Resume.extracted_skills), joinedload(Resume.analysis))
        .where(Resume.user_id == user.id)
        .order_by(Resume.is_primary.desc(), Resume.created_at.desc())
    )
    if not resume:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please upload a resume first to generate job matches.",
        )
    return resume


def compute_and_store_match(db: Session, resume: Resume, job: Job, user: Optional[User] = None) -> JobMatch:
    resume_skills = [s.skill_name for s in resume.extracted_skills]
    candidate_years = float(
        (resume.parsed_data or {}).get("estimated_years_experience", 0.0)
        or (user.profile.years_experience if user and user.profile else 0.0)
    )
    job_skills = [
        {"skill_name": js.skill_name, "is_required": js.is_required, "weight": js.weight}
        for js in job.skills
    ]
    res = compute_job_match(
        resume_text=resume.raw_text,
        resume_skills=resume_skills,
        candidate_years=candidate_years,
        job_title=job.title,
        job_description=job.description,
        job_requirements=job.requirements,
        job_skills=job_skills,
        experience_min=job.experience_min,
        experience_max=job.experience_max,
    )

    now = datetime.now(timezone.utc)
    existing = db.scalar(
        select(JobMatch).where(JobMatch.resume_id == resume.id, JobMatch.job_id == job.id)
    )
    if existing:
        for k, v in res.items():
            setattr(existing, k, v)
        existing.computed_at = now
        match = existing
    else:
        match = JobMatch(resume_id=resume.id, job_id=job.id, computed_at=now, **res)
        db.add(match)
    db.flush()
    return match


def analyze_matches_for_resume(
    db: Session, user: User, resume_id: Optional[int] = None, job_id: Optional[int] = None
) -> List[JobMatch]:
    resume = get_candidate_resume(db, user, resume_id)
    if job_id is not None:
        job = db.scalar(select(Job).options(joinedload(Job.skills)).where(Job.id == job_id))
        if not job:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found.")
        jobs = [job]
    else:
        jobs = db.scalars(select(Job).options(joinedload(Job.skills)).where(Job.is_active == True)).unique().all()

    matches = [compute_and_store_match(db, resume, job, user) for job in jobs]
    matches.sort(key=lambda m: m.overall_score, reverse=True)
    log_activity(
        db,
        "matching.analyze",
        user_id=user.id,
        entity_type="resume",
        entity_id=resume.id,
        details={"jobs_evaluated": len(matches)},
    )
    db.commit()
    return matches
