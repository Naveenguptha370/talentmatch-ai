from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.api.deps import get_current_user
from app.api.jobs import _serialize_job
from app.database.session import get_db
from app.models.job import Job, JobMatch
from app.models.user import User
from app.schemas.matching import JobMatchOut, MatchAnalyzeRequest
from app.services.matching_service import (
    analyze_matches_for_resume,
    compute_and_store_match,
    get_candidate_resume,
)

router = APIRouter(prefix="/matching", tags=["Intelligent Job Matching"])


def _to_out(match: JobMatch, db: Session, user: User) -> JobMatchOut:
    job = db.scalar(select(Job).options(joinedload(Job.skills)).where(Job.id == match.job_id))
    return JobMatchOut(
        id=match.id,
        resume_id=match.resume_id,
        job_id=match.job_id,
        overall_score=match.overall_score,
        tfidf_score=match.tfidf_score,
        semantic_score=match.semantic_score,
        skill_match_score=match.skill_match_score,
        experience_score=match.experience_score,
        matched_skills=match.matched_skills or [],
        missing_skills=match.missing_skills or [],
        explanation=match.explanation,
        algorithm_version=match.algorithm_version,
        computed_at=match.computed_at,
        job=_serialize_job(job, db, user) if job else None,
    )


@router.post("/analyze", response_model=List[JobMatchOut])
def analyze_matches(
    payload: Optional[MatchAnalyzeRequest] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resume_id = payload.resume_id if payload else None
    job_id = payload.job_id if payload else None
    matches = analyze_matches_for_resume(db, current_user, resume_id=resume_id, job_id=job_id)
    return [_to_out(m, db, current_user) for m in matches]


@router.get("/recommendations", response_model=List[JobMatchOut])
def get_recommendations(
    resume_id: Optional[int] = Query(default=None),
    location: Optional[str] = Query(default=None),
    employment_type: Optional[str] = Query(default=None),
    min_salary: Optional[int] = Query(default=None, ge=0),
    max_experience: Optional[float] = Query(default=None, ge=0),
    min_score: Optional[float] = Query(default=None, ge=0, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resume = get_candidate_resume(db, current_user, resume_id)
    existing = (
        db.scalars(
            select(JobMatch)
            .where(JobMatch.resume_id == resume.id)
            .order_by(JobMatch.overall_score.desc())
        )
        .all()
    )
    active_jobs = db.scalars(select(Job).options(joinedload(Job.skills)).where(Job.is_active == True)).unique().all()
    existing_job_ids = {m.job_id for m in existing}
    missing_jobs = [j for j in active_jobs if j.id not in existing_job_ids]
    if missing_jobs:
        for j in missing_jobs:
            compute_and_store_match(db, resume, j, current_user)
        db.commit()
        existing = (
            db.scalars(
                select(JobMatch)
                .where(JobMatch.resume_id == resume.id)
                .order_by(JobMatch.overall_score.desc())
            )
            .all()
        )

    results: List[JobMatchOut] = []
    for m in existing:
        out = _to_out(m, db, current_user)
        if not out.job or not out.job.is_active:
            continue
        if location and location.lower() not in out.job.location.lower():
            continue
        if employment_type and out.job.employment_type != employment_type:
            continue
        if min_salary is not None and (out.job.salary_max or out.job.salary_min or 0) < min_salary:
            continue
        if max_experience is not None and out.job.experience_min > max_experience:
            continue
        if min_score is not None and out.overall_score < min_score:
            continue
        results.append(out)
    return results


@router.get("/{job_id}", response_model=JobMatchOut)
def get_job_match(
    job_id: int,
    resume_id: Optional[int] = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    job = db.scalar(select(Job).options(joinedload(Job.skills)).where(Job.id == job_id))
    if not job:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found.")
    resume = get_candidate_resume(db, current_user, resume_id)
    match = compute_and_store_match(db, resume, job, current_user)
    db.commit()
    return _to_out(match, db, current_user)
