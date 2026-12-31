from typing import List, Optional
from fastapi import APIRouter, Depends, File, HTTPException, Query, Request, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.ai.assistant import generate_improvement_suggestions
from app.api.deps import get_current_user
from app.core.config import settings
from app.core.rate_limit import client_ip, rate_limiter
from app.database.session import get_db
from app.models.application import Application
from app.models.job import Job, JobMatch
from app.models.resume import Resume
from app.models.user import Recruiter, User
from app.schemas.common import MessageResponse
from app.schemas.resume import (
    AnalyzeRequest,
    ImprovementAssistantOut,
    ResumeAnalysisOut,
    ResumeDetailOut,
    ResumeSummaryOut,
)
from app.services.resume_service import (
    delete_resume_record,
    get_resume_detail,
    run_resume_analysis,
    store_and_parse_resume,
)
from app.utils.file_validation import validate_resume_upload

router = APIRouter(prefix="/resumes", tags=["Resumes"])


def _check_resume_access(resume: Resume, user: User, db: Session | None = None) -> None:
    if resume.user_id == user.id or user.role == "admin":
        return
    if user.role == "recruiter" and db is not None:
        rec = db.scalar(select(Recruiter).where(Recruiter.user_id == user.id))
        if rec:
            has_application = db.scalar(
                select(Application.id)
                .join(Job, Application.job_id == Job.id)
                .where(
                    Job.recruiter_id == rec.id,
                    Application.resume_id == resume.id,
                )
            )
            if has_application is not None:
                return
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="You do not have access to this resume.",
    )


@router.post("/upload", response_model=ResumeDetailOut, status_code=status.HTTP_201_CREATED)
async def upload_resume(
    request: Request,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rate_limiter.check(f"upload:{current_user.id}:{client_ip(request)}", settings.RATE_LIMIT_UPLOAD_PER_MINUTE)
    content, file_type, safe_name = await validate_resume_upload(file)
    resume = store_and_parse_resume(
        db, current_user, content, file_type, safe_name, ip=client_ip(request)
    )
    return ResumeDetailOut.model_validate(resume)


@router.get("", response_model=List[ResumeSummaryOut])
def list_resumes(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resumes = (
        db.scalars(
            select(Resume)
            .options(joinedload(Resume.analysis), joinedload(Resume.extracted_skills))
            .where(Resume.user_id == current_user.id)
            .order_by(Resume.is_primary.desc(), Resume.created_at.desc())
        )
        .unique()
        .all()
    )
    return [
        ResumeSummaryOut(
            id=r.id,
            original_filename=r.original_filename,
            file_type=r.file_type,
            file_size_bytes=r.file_size_bytes,
            is_primary=r.is_primary,
            created_at=r.created_at,
            updated_at=r.updated_at,
            skill_count=len(r.extracted_skills),
            overall_score=r.analysis.overall_score if r.analysis else None,
            ats_score=r.analysis.ats_score if r.analysis else None,
        )
        for r in resumes
    ]


@router.get("/{resume_id}", response_model=ResumeDetailOut)
def get_resume(
    resume_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resume = get_resume_detail(db, resume_id)
    _check_resume_access(resume, current_user, db)
    return ResumeDetailOut.model_validate(resume)


@router.post("/{resume_id}/primary", response_model=MessageResponse)
def set_primary_resume(
    resume_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resume = get_resume_detail(db, resume_id)
    _check_resume_access(resume, current_user)
    user_resumes = db.scalars(select(Resume).where(Resume.user_id == resume.user_id)).all()
    for r in user_resumes:
        r.is_primary = r.id == resume.id
    db.commit()
    return MessageResponse(message="Primary resume updated.")


@router.delete("/{resume_id}", response_model=MessageResponse)
def delete_resume(
    resume_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resume = get_resume_detail(db, resume_id)
    _check_resume_access(resume, current_user)
    delete_resume_record(db, resume, current_user)
    return MessageResponse(message="Resume deleted successfully.")


@router.post("/{resume_id}/analyze", response_model=ResumeAnalysisOut)
def analyze_resume_endpoint(
    resume_id: int,
    payload: Optional[AnalyzeRequest] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resume = get_resume_detail(db, resume_id)
    _check_resume_access(resume, current_user)
    target_job_id = payload.target_job_id if payload else None
    analysis = run_resume_analysis(db, resume, current_user, target_job_id=target_job_id)
    return ResumeAnalysisOut.model_validate(analysis)


@router.post("/{resume_id}/improve", response_model=ImprovementAssistantOut)
async def improve_resume_endpoint(
    resume_id: int,
    target_job_id: Optional[int] = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resume = get_resume_detail(db, resume_id)
    _check_resume_access(resume, current_user)
    skills = [s.skill_name for s in resume.extracted_skills]

    job_title = None
    job_desc = None
    job_missing = None
    job_matched = None
    if target_job_id is not None:
        job = db.scalar(select(Job).options(joinedload(Job.skills)).where(Job.id == target_job_id))
        if job:
            job_title = job.title
            job_desc = job.description
            match = db.scalar(
                select(JobMatch).where(JobMatch.resume_id == resume.id, JobMatch.job_id == job.id)
            )
            if match:
                job_missing = match.missing_skills
                job_matched = match.matched_skills
            else:
                skill_set = {s.lower() for s in skills}
                job_matched = [js.skill_name for js in job.skills if js.skill_name.lower() in skill_set]
                job_missing = [js.skill_name for js in job.skills if js.skill_name.lower() not in skill_set]

    result = await generate_improvement_suggestions(
        raw_text=resume.raw_text,
        parsed_data=resume.parsed_data or {},
        extracted_skills=skills,
        job_title=job_title,
        job_description=job_desc,
        job_missing_skills=job_missing,
        job_matched_skills=job_matched,
    )
    return ImprovementAssistantOut(**result)


@router.get("/{resume_id}/download")
def download_private_resume(
    resume_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resume = get_resume_detail(db, resume_id)
    _check_resume_access(resume, current_user, db)
    file_path = settings.upload_path / resume.stored_filename
    if not file_path.exists():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Stored file not found.")
    media = (
        "application/pdf"
        if resume.file_type == "pdf"
        else "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    )
    return FileResponse(path=str(file_path), media_type=media, filename=resume.original_filename)
