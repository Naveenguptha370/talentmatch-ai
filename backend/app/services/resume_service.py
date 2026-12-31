from datetime import datetime, timezone
from pathlib import Path
from typing import List, Optional
from uuid import uuid4
from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.ai.analyzer import analyze_resume
from app.ai.parser import parse_resume
from app.core.config import settings
from app.models.job import Job
from app.models.resume import ExtractedSkill, Resume, ResumeAnalysis
from app.models.user import User
from app.services.activity_service import log_activity
from app.services.notification_service import create_notification


def store_and_parse_resume(
    db: Session,
    user: User,
    content: bytes,
    file_type: str,
    original_filename: str,
    ip: Optional[str] = None,
) -> Resume:
    raw_text, parsed_data, skills_meta = parse_resume(content, file_type)
    if len(raw_text.strip()) < 20:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Could not extract meaningful text from this file. Ensure it is not a scanned image-only PDF.",
        )

    stored_name = f"{uuid4().hex}.{file_type}"
    dest = settings.upload_path / stored_name
    dest.write_bytes(content)

    existing_count = len(db.scalars(select(Resume.id).where(Resume.user_id == user.id)).all())
    is_primary = existing_count == 0

    resume = Resume(
        user_id=user.id,
        original_filename=original_filename,
        stored_filename=stored_name,
        file_type=file_type,
        file_size_bytes=len(content),
        raw_text=raw_text,
        parsed_data=parsed_data,
        is_primary=is_primary,
    )
    db.add(resume)
    db.flush()

    for sm in skills_meta:
        db.add(
            ExtractedSkill(
                resume_id=resume.id,
                skill_name=sm["skill_name"],
                category=sm["category"],
                confidence=sm["confidence"],
                source_section=sm["source_section"],
            )
        )

    # Update profile years_experience if currently 0 and resume shows experience
    if user.profile and user.profile.years_experience == 0 and parsed_data.get("estimated_years_experience", 0) > 0:
        user.profile.years_experience = parsed_data["estimated_years_experience"]

    log_activity(
        db,
        "resume.upload",
        user_id=user.id,
        entity_type="resume",
        entity_id=resume.id,
        details={"filename": original_filename, "file_type": file_type, "skills_found": len(skills_meta)},
        ip_address=ip,
    )
    db.flush()

    # Automatically run initial AI analysis so dashboards are immediately populated
    run_resume_analysis(db, resume, user, target_job_id=None, commit=False)
    db.commit()
    return get_resume_detail(db, resume.id)


def run_resume_analysis(
    db: Session,
    resume: Resume,
    user: User,
    target_job_id: Optional[int] = None,
    commit: bool = True,
) -> ResumeAnalysis:
    skills_rows = db.scalars(select(ExtractedSkill).where(ExtractedSkill.resume_id == resume.id)).all()
    skills_meta = [
        {
            "skill_name": s.skill_name,
            "category": s.category,
            "confidence": s.confidence,
            "source_section": s.source_section,
        }
        for s in skills_rows
    ]

    target_skills: Optional[List[str]] = None
    if target_job_id is not None:
        job = db.scalar(select(Job).options(joinedload(Job.skills)).where(Job.id == target_job_id))
        if job and job.skills:
            target_skills = [js.skill_name for js in job.skills]

    result = analyze_resume(resume.raw_text, resume.parsed_data or {}, skills_meta, target_skills=target_skills)
    existing = db.scalar(select(ResumeAnalysis).where(ResumeAnalysis.resume_id == resume.id))
    now = datetime.now(timezone.utc)
    if existing:
        for k, v in result.items():
            setattr(existing, k, v)
        existing.analyzed_at = now
        analysis = existing
    else:
        analysis = ResumeAnalysis(resume_id=resume.id, analyzed_at=now, **result)
        db.add(analysis)

    create_notification(
        db,
        user_id=user.id,
        title="Resume analysis completed",
        message=f"'{resume.original_filename}' scored {result['overall_score']}/100 (estimated heuristic score).",
        notification_type="resume",
        link=f"/resumes/{resume.id}",
    )
    log_activity(
        db,
        "resume.analyze",
        user_id=user.id,
        entity_type="resume",
        entity_id=resume.id,
        details={"overall_score": result["overall_score"], "ats_score": result["ats_score"]},
    )
    if commit:
        db.commit()
        db.refresh(analysis)
    else:
        db.flush()
    return analysis


def get_resume_detail(db: Session, resume_id: int) -> Resume:
    resume = db.scalar(
        select(Resume)
        .options(joinedload(Resume.extracted_skills), joinedload(Resume.analysis))
        .where(Resume.id == resume_id)
    )
    if not resume:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resume not found.")
    return resume


def delete_resume_record(db: Session, resume: Resume, user: User) -> None:
    file_path: Path = settings.upload_path / resume.stored_filename
    was_primary = resume.is_primary
    resume_id = resume.id
    filename = resume.original_filename
    db.delete(resume)
    db.flush()
    if was_primary:
        next_resume = db.scalar(
            select(Resume).where(Resume.user_id == user.id).order_by(Resume.created_at.desc())
        )
        if next_resume:
            next_resume.is_primary = True
    log_activity(
        db,
        "resume.delete",
        user_id=user.id,
        entity_type="resume",
        entity_id=resume_id,
        details={"filename": filename},
    )
    db.commit()
    if file_path.exists():
        try:
            file_path.unlink()
        except OSError:
            pass
