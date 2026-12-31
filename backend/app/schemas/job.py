from datetime import datetime
from typing import List, Literal, Optional
from pydantic import BaseModel, Field

from app.schemas.common import ORMModel

EmploymentType = Literal["full-time", "part-time", "contract", "internship", "remote"]


class JobSkillIn(BaseModel):
    skill_name: str = Field(min_length=1, max_length=120)
    is_required: bool = True
    weight: float = Field(default=1.0, ge=0.1, le=5.0)


class JobSkillOut(ORMModel):
    id: int
    skill_name: str
    is_required: bool
    weight: float


class JobCreate(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    company: str = Field(min_length=2, max_length=180)
    description: str = Field(min_length=20, max_length=10000)
    requirements: Optional[str] = Field(default=None, max_length=5000)
    location: str = Field(min_length=2, max_length=150)
    is_remote: bool = False
    employment_type: EmploymentType = "full-time"
    experience_min: float = Field(default=0.0, ge=0, le=40)
    experience_max: float = Field(default=5.0, ge=0, le=40)
    salary_min: Optional[int] = Field(default=None, ge=0)
    salary_max: Optional[int] = Field(default=None, ge=0)
    currency: str = Field(default="USD", max_length=10)
    application_deadline: Optional[datetime] = None
    skills: List[JobSkillIn] = Field(default_factory=list)


class JobUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=3, max_length=200)
    company: Optional[str] = Field(default=None, min_length=2, max_length=180)
    description: Optional[str] = Field(default=None, min_length=20, max_length=10000)
    requirements: Optional[str] = Field(default=None, max_length=5000)
    location: Optional[str] = Field(default=None, min_length=2, max_length=150)
    is_remote: Optional[bool] = None
    employment_type: Optional[EmploymentType] = None
    experience_min: Optional[float] = Field(default=None, ge=0, le=40)
    experience_max: Optional[float] = Field(default=None, ge=0, le=40)
    salary_min: Optional[int] = Field(default=None, ge=0)
    salary_max: Optional[int] = Field(default=None, ge=0)
    currency: Optional[str] = Field(default=None, max_length=10)
    is_active: Optional[bool] = None
    application_deadline: Optional[datetime] = None
    skills: Optional[List[JobSkillIn]] = None


class JobOut(ORMModel):
    id: int
    recruiter_id: int
    title: str
    company: str
    description: str
    requirements: Optional[str] = None
    location: str
    is_remote: bool
    employment_type: str
    experience_min: float
    experience_max: float
    salary_min: Optional[int] = None
    salary_max: Optional[int] = None
    currency: str
    is_active: bool
    posted_date: datetime
    application_deadline: Optional[datetime] = None
    skills: List[JobSkillOut] = Field(default_factory=list)
    application_count: int = 0
    is_saved: bool = False
    has_applied: bool = False
