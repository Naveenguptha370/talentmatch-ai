from typing import Any, Dict, List, Optional
from pydantic import BaseModel

from app.schemas.notification import ActivityLogOut


class CandidateDashboardOut(BaseModel):
    resume_score: Optional[float] = None
    ats_score: Optional[float] = None
    uploaded_resumes: int
    recommended_jobs_count: int
    applications_submitted: int
    shortlisted_count: int
    saved_jobs_count: int
    unread_notifications: int
    skills_breakdown: List[Dict[str, Any]]
    score_dimensions: List[Dict[str, Any]]
    application_status_counts: List[Dict[str, Any]]
    top_matches: List[Dict[str, Any]]
    recent_activities: List[ActivityLogOut]


class RecruiterDashboardOut(BaseModel):
    active_jobs: int
    total_jobs: int
    total_applications: int
    shortlisted_candidates: int
    interviews_scheduled: int
    average_match_score: float
    application_pipeline: List[Dict[str, Any]]
    top_candidates: List[Dict[str, Any]]
    jobs_overview: List[Dict[str, Any]]
    recent_activities: List[ActivityLogOut]


class AdminDashboardOut(BaseModel):
    total_users: int
    total_candidates: int
    total_recruiters: int
    total_admins: int
    active_jobs: int
    total_jobs: int
    total_resumes: int
    total_applications: int
    role_distribution: List[Dict[str, Any]]
    application_distribution: List[Dict[str, Any]]
    recent_activities: List[ActivityLogOut]
    avg_resume_score: Optional[float] = None
