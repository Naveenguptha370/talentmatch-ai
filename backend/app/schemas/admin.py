from typing import Literal, Optional
from pydantic import BaseModel


class AdminUserUpdate(BaseModel):
    is_active: Optional[bool] = None
    role: Optional[Literal["candidate", "recruiter", "admin"]] = None
    is_verified: Optional[bool] = None


class AdminJobModerationUpdate(BaseModel):
    is_active: bool
