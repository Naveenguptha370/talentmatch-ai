from datetime import datetime
from typing import Literal, Optional
from pydantic import BaseModel, EmailStr, Field, field_validator

from app.schemas.common import ORMModel

RoleType = Literal["candidate", "recruiter", "admin"]


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    full_name: str = Field(min_length=2, max_length=150)
    role: Literal["candidate", "recruiter"] = "candidate"
    company_name: Optional[str] = Field(default=None, max_length=180)
    company_website: Optional[str] = Field(default=None, max_length=300)

    @field_validator("password")
    @classmethod
    def validate_password_strength(cls, v: str) -> str:
        if not any(c.isalpha() for c in v) or not any(c.isdigit() for c in v):
            raise ValueError("Password must contain at least one letter and one number.")
        return v


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    token: str = Field(min_length=16, max_length=256)
    new_password: str = Field(min_length=8, max_length=128)

    @field_validator("new_password")
    @classmethod
    def validate_password_strength(cls, v: str) -> str:
        if not any(c.isalpha() for c in v) or not any(c.isdigit() for c in v):
            raise ValueError("Password must contain at least one letter and one number.")
        return v


class UserProfileOut(ORMModel):
    headline: Optional[str] = None
    bio: Optional[str] = None
    phone: Optional[str] = None
    location: Optional[str] = None
    linkedin_url: Optional[str] = None
    github_url: Optional[str] = None
    portfolio_url: Optional[str] = None
    years_experience: float = 0.0
    preferred_locations: Optional[str] = None
    preferred_job_types: Optional[str] = None
    theme_preference: str = "light"


class UserProfileUpdate(BaseModel):
    full_name: Optional[str] = Field(default=None, min_length=2, max_length=150)
    headline: Optional[str] = Field(default=None, max_length=200)
    bio: Optional[str] = Field(default=None, max_length=2000)
    phone: Optional[str] = Field(default=None, max_length=40)
    location: Optional[str] = Field(default=None, max_length=150)
    linkedin_url: Optional[str] = Field(default=None, max_length=300)
    github_url: Optional[str] = Field(default=None, max_length=300)
    portfolio_url: Optional[str] = Field(default=None, max_length=300)
    years_experience: Optional[float] = Field(default=None, ge=0, le=60)
    preferred_locations: Optional[str] = Field(default=None, max_length=300)
    preferred_job_types: Optional[str] = Field(default=None, max_length=200)
    theme_preference: Optional[Literal["light", "dark"]] = None
    company_name: Optional[str] = Field(default=None, max_length=180)
    company_website: Optional[str] = Field(default=None, max_length=300)
    company_description: Optional[str] = Field(default=None, max_length=2000)


class RecruiterOut(ORMModel):
    id: int
    company_name: str
    company_website: Optional[str] = None
    company_description: Optional[str] = None
    department: Optional[str] = None
    is_verified: bool


class UserOut(ORMModel):
    id: int
    email: EmailStr
    full_name: str
    role: str
    is_active: bool
    is_verified: bool
    created_at: datetime
    profile: Optional[UserProfileOut] = None
    recruiter_record: Optional[RecruiterOut] = None


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user: UserOut


class ForgotPasswordResponse(BaseModel):
    message: str
    dev_reset_token: Optional[str] = None
