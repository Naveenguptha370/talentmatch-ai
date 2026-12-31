from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel

from app.schemas.common import ORMModel
from app.schemas.job import JobOut


class MatchAnalyzeRequest(BaseModel):
    resume_id: Optional[int] = None
    job_id: Optional[int] = None


class JobMatchOut(ORMModel):
    id: int
    resume_id: int
    job_id: int
    overall_score: float
    tfidf_score: float
    semantic_score: float
    skill_match_score: float
    experience_score: float
    matched_skills: List[str]
    missing_skills: List[str]
    explanation: str
    algorithm_version: str
    computed_at: datetime
    job: Optional[JobOut] = None
