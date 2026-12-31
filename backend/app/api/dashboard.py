from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_roles
from app.database.session import get_db
from app.models.user import User
from app.schemas.dashboard import AdminDashboardOut, CandidateDashboardOut, RecruiterDashboardOut
from app.services.dashboard_service import (
    get_admin_dashboard,
    get_candidate_dashboard,
    get_recruiter_dashboard,
)

router = APIRouter(prefix="/dashboard", tags=["Dashboards"])


@router.get("/candidate", response_model=CandidateDashboardOut)
def candidate_dashboard(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return CandidateDashboardOut(**get_candidate_dashboard(db, current_user))


@router.get("/recruiter", response_model=RecruiterDashboardOut)
def recruiter_dashboard(
    current_user: User = Depends(require_roles("recruiter", "admin")),
    db: Session = Depends(get_db),
):
    return RecruiterDashboardOut(**get_recruiter_dashboard(db, current_user))


@router.get("/admin", response_model=AdminDashboardOut)
def admin_dashboard(
    _admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    return AdminDashboardOut(**get_admin_dashboard(db))
