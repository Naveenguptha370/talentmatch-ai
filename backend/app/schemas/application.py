from datetime import datetime
from typing import Literal, Optional
from pydantic import BaseModel, Field

from app.schemas.common import ORMModel

ApplicationStatus = Literal[
    "applied", "under_review", "shortlisted", "interview", "rejected", "hired", "withdrawn"
]


class ApplicationCreate(BaseModel):
    job_id: int
    resume_id: Optional[int] = None
    cover_letter: Optional[str] = Field(default=None, max_length=4000)


class ApplicationStatusUpdate(BaseModel):
    status: ApplicationStatus
    recruiter_notes: Optional[str] = Field(default=None, max_length=2000)


class ApplicationOut(ORMModel):
    id: int
    job_id: int
    candidate_id: int
    resume_id: Optional[int] = None
    status: str
    match_score: Optional[float] = None
    cover_letter: Optional[str] = None
    recruiter_notes: Optional[str] = None
    applied_at: datetime
    updated_at: datetime
    job_title: Optional[str] = None
    company: Optional[str] = None
    location: Optional[str] = None
    candidate_name: Optional[str] = None
    candidate_email: Optional[str] = None
    candidate_headline: Optional[str] = None
    candidate_skills: list[str] = Field(default_factory=list)
    resume_score: Optional[float] = None
