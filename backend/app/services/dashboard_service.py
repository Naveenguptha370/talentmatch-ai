from collections import Counter
from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.models.application import Application
from app.models.job import Job, JobMatch, SavedJob
from app.models.resume import Resume, ResumeAnalysis
from app.models.system import ActivityLog, Notification
from app.models.user import Recruiter, User


def _format_activities(db: Session, logs):
    out = []
    for log in logs:
        email = log.user.email if log.user else None
        out.append(
            {
                "id": log.id,
                "user_id": log.user_id,
                "user_email": email,
                "action": log.action,
                "entity_type": log.entity_type,
                "entity_id": log.entity_id,
                "details": log.details or {},
                "created_at": log.created_at,
            }
        )
    return out


def get_candidate_dashboard(db: Session, user: User) -> dict:
    resumes = (
        db.scalars(
            select(Resume)
            .options(joinedload(Resume.analysis), joinedload(Resume.extracted_skills))
            .where(Resume.user_id == user.id)
            .order_by(Resume.is_primary.desc(), Resume.created_at.desc())
        )
        .unique()
        .all()
    )
    primary = resumes[0] if resumes else None
    analysis = primary.analysis if primary else None

    apps = db.scalars(select(Application).where(Application.candidate_id == user.id)).all()
    status_counts = Counter(a.status for a in apps)
    saved_count = db.scalar(select(func.count(SavedJob.id)).where(SavedJob.user_id == user.id)) or 0
    unread_count = (
        db.scalar(
            select(func.count(Notification.id)).where(
                Notification.user_id == user.id, Notification.is_read == False
            )
        )
        or 0
    )

    skills_breakdown = []
    score_dimensions = []
    top_matches = []
    rec_count = 0

    if primary:
        cat_counts = Counter(s.category for s in primary.extracted_skills)
        skills_breakdown = [
            {"category": cat.title(), "count": cnt} for cat, cnt in cat_counts.most_common()
        ]
        if analysis:
            score_dimensions = [
                {"metric": "Skills", "score": analysis.skills_score},
                {"metric": "Experience", "score": analysis.experience_score},
                {"metric": "Education", "score": analysis.education_score},
                {"metric": "Keywords", "score": analysis.keyword_score},
                {"metric": "Structure", "score": analysis.structure_score},
                {"metric": "ATS Est.", "score": analysis.ats_score},
            ]
        matches = (
            db.scalars(
                select(JobMatch)
                .options(joinedload(JobMatch.job))
                .where(JobMatch.resume_id == primary.id)
                .order_by(JobMatch.overall_score.desc())
                .limit(5)
            )
            .unique()
            .all()
        )
        rec_count = db.scalar(select(func.count(JobMatch.id)).where(JobMatch.resume_id == primary.id)) or 0
        top_matches = [
            {
                "job_id": m.job_id,
                "title": m.job.title if m.job else "",
                "company": m.job.company if m.job else "",
                "location": m.job.location if m.job else "",
                "overall_score": m.overall_score,
                "skill_match_score": m.skill_match_score,
                "missing_count": len(m.missing_skills or []),
            }
            for m in matches
            if m.job and m.job.is_active
        ]

    logs = (
        db.scalars(
            select(ActivityLog)
            .options(joinedload(ActivityLog.user))
            .where(ActivityLog.user_id == user.id)
            .order_by(ActivityLog.created_at.desc())
            .limit(8)
        )
        .unique()
        .all()
    )

    return {
        "resume_score": analysis.overall_score if analysis else None,
        "ats_score": analysis.ats_score if analysis else None,
        "uploaded_resumes": len(resumes),
        "recommended_jobs_count": rec_count,
        "applications_submitted": len(apps),
        "shortlisted_count": status_counts.get("shortlisted", 0) + status_counts.get("interview", 0),
        "saved_jobs_count": saved_count,
        "unread_notifications": unread_count,
        "skills_breakdown": skills_breakdown,
        "score_dimensions": score_dimensions,
        "application_status_counts": [
            {"status": k.replace("_", " ").title(), "count": v} for k, v in status_counts.items()
        ],
        "top_matches": top_matches,
        "recent_activities": _format_activities(db, logs),
    }


def get_recruiter_dashboard(db: Session, user: User) -> dict:
    recruiter = db.scalar(select(Recruiter).where(Recruiter.user_id == user.id))
    if not recruiter and user.role == "admin":
        jobs = db.scalars(select(Job).options(joinedload(Job.applications))).unique().all()
    elif recruiter:
        jobs = (
            db.scalars(
                select(Job).options(joinedload(Job.applications)).where(Job.recruiter_id == recruiter.id)
            )
            .unique()
            .all()
        )
    else:
        jobs = []

    job_ids = [j.id for j in jobs]
    apps = []
    if job_ids:
        apps = (
            db.scalars(
                select(Application)
                .options(joinedload(Application.candidate), joinedload(Application.job))
                .where(Application.job_id.in_(job_ids))
                .order_by(Application.match_score.desc().nulls_last(), Application.applied_at.desc())
            )
            .unique()
            .all()
        )

    pipeline_counts = Counter(a.status for a in apps)
    scored = [a.match_score for a in apps if a.match_score is not None]
    avg_match = round(sum(scored) / len(scored), 1) if scored else 0.0

    top_candidates = [
        {
            "application_id": a.id,
            "candidate_name": a.candidate.full_name if a.candidate else "Candidate",
            "candidate_email": a.candidate.email if a.candidate else "",
            "job_title": a.job.title if a.job else "",
            "match_score": a.match_score,
            "status": a.status,
            "applied_at": a.applied_at.isoformat(),
        }
        for a in apps[:6]
    ]

    jobs_overview = [
        {
            "id": j.id,
            "title": j.title,
            "company": j.company,
            "location": j.location,
            "is_active": j.is_active,
            "application_count": len(j.applications),
            "shortlisted": sum(1 for a in j.applications if a.status == "shortlisted"),
        }
        for j in jobs
    ]

    logs = (
        db.scalars(
            select(ActivityLog)
            .options(joinedload(ActivityLog.user))
            .where(ActivityLog.user_id == user.id)
            .order_by(ActivityLog.created_at.desc())
            .limit(8)
        )
        .unique()
        .all()
    )

    return {
        "active_jobs": sum(1 for j in jobs if j.is_active),
        "total_jobs": len(jobs),
        "total_applications": len(apps),
        "shortlisted_candidates": pipeline_counts.get("shortlisted", 0),
        "interviews_scheduled": pipeline_counts.get("interview", 0),
        "average_match_score": avg_match,
        "application_pipeline": [
            {"stage": s.replace("_", " ").title(), "count": pipeline_counts.get(s, 0)}
            for s in ("applied", "under_review", "shortlisted", "interview", "hired", "rejected")
        ],
        "top_candidates": top_candidates,
        "jobs_overview": jobs_overview,
        "recent_activities": _format_activities(db, logs),
    }


def get_admin_dashboard(db: Session) -> dict:
    users = db.scalars(select(User)).all()
    role_counts = Counter(u.role for u in users)
    jobs = db.scalars(select(Job)).all()
    total_resumes = db.scalar(select(func.count(Resume.id))) or 0
    apps = db.scalars(select(Application)).all()
    app_counts = Counter(a.status for a in apps)
    avg_score = db.scalar(select(func.avg(ResumeAnalysis.overall_score)))

    logs = (
        db.scalars(
            select(ActivityLog)
            .options(joinedload(ActivityLog.user))
            .order_by(ActivityLog.created_at.desc())
            .limit(15)
        )
        .unique()
        .all()
    )

    return {
        "total_users": len(users),
        "total_candidates": role_counts.get("candidate", 0),
        "total_recruiters": role_counts.get("recruiter", 0),
        "total_admins": role_counts.get("admin", 0),
        "active_jobs": sum(1 for j in jobs if j.is_active),
        "total_jobs": len(jobs),
        "total_resumes": total_resumes,
        "total_applications": len(apps),
        "role_distribution": [
            {"role": r.title(), "count": role_counts.get(r, 0)}
            for r in ("candidate", "recruiter", "admin")
        ],
        "application_distribution": [
            {"status": s.replace("_", " ").title(), "count": c} for s, c in app_counts.items()
        ],
        "recent_activities": _format_activities(db, logs),
        "avg_resume_score": round(float(avg_score), 1) if avg_score is not None else None,
    }
