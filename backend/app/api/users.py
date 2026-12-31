from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database.session import get_db
from app.models.user import Recruiter, User, UserProfile
from app.schemas.auth import UserOut, UserProfileUpdate
from app.services.activity_service import log_activity

router = APIRouter(prefix="/users", tags=["Users & Profiles"])


@router.get("/profile", response_model=UserOut)
def get_profile(current_user: User = Depends(get_current_user)):
    return UserOut.model_validate(current_user)


@router.put("/profile", response_model=UserOut)
def update_profile(
    payload: UserProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if payload.full_name is not None:
        current_user.full_name = payload.full_name.strip()

    if not current_user.profile:
        current_user.profile = UserProfile(user_id=current_user.id)
        db.add(current_user.profile)

    profile_fields = [
        "headline", "bio", "phone", "location", "linkedin_url", "github_url",
        "portfolio_url", "years_experience", "preferred_locations",
        "preferred_job_types", "theme_preference",
    ]
    for field in profile_fields:
        value = getattr(payload, field)
        if value is not None:
            setattr(current_user.profile, field, value)

    if current_user.role == "recruiter":
        if not current_user.recruiter_record:
            current_user.recruiter_record = Recruiter(
                user_id=current_user.id,
                company_name=payload.company_name or f"{current_user.full_name}'s Company",
            )
            db.add(current_user.recruiter_record)
        for rf in ("company_name", "company_website", "company_description"):
            val = getattr(payload, rf)
            if val is not None:
                setattr(current_user.recruiter_record, rf, val)

    log_activity(db, "profile.update", user_id=current_user.id, entity_type="user", entity_id=current_user.id)
    db.commit()
    db.refresh(current_user)
    return UserOut.model_validate(current_user)
