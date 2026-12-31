from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel

from app.schemas.common import ORMModel


class ExtractedSkillOut(ORMModel):
    id: int
    skill_name: str
    category: str
    confidence: float
    source_section: str


class ResumeAnalysisOut(ORMModel):
    id: int
    resume_id: int
    overall_score: float
    skills_score: float
    experience_score: float
    education_score: float
    keyword_score: float
    ats_score: float
    structure_score: float
    estimated_years_experience: float
    word_count: int
    summary_text: str
    formatting_feedback: List[str]
    missing_skills: List[str]
    improvement_suggestions: List[str]
    ats_indicators: Dict[str, bool]
    disclaimer: str
    analyzed_at: datetime


class ResumeSummaryOut(ORMModel):
    id: int
    original_filename: str
    file_type: str
    file_size_bytes: int
    is_primary: bool
    created_at: datetime
    updated_at: datetime
    skill_count: int = 0
    overall_score: Optional[float] = None
    ats_score: Optional[float] = None


class ResumeDetailOut(ORMModel):
    id: int
    user_id: int
    original_filename: str
    file_type: str
    file_size_bytes: int
    is_primary: bool
    parsed_data: Dict[str, Any]
    extracted_skills: List[ExtractedSkillOut]
    analysis: Optional[ResumeAnalysisOut] = None
    created_at: datetime
    updated_at: datetime


class AnalyzeRequest(BaseModel):
    target_job_id: Optional[int] = None


class ImprovementAssistantOut(BaseModel):
    provider: str
    non_fabrication_notice: str
    summary_suggestion: str
    missing_keywords: List[str]
    skill_recommendations: List[str]
    project_recommendations: List[str]
    experience_improvements: List[str]
    job_tailoring_checklist: List[str]
