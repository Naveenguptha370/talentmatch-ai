from datetime import datetime
from typing import Optional
from app.schemas.common import ORMModel


class NotificationOut(ORMModel):
    id: int
    title: str
    message: str
    notification_type: str
    link: Optional[str] = None
    is_read: bool
    created_at: datetime


class ActivityLogOut(ORMModel):
    id: int
    user_id: Optional[int] = None
    user_email: Optional[str] = None
    action: str
    entity_type: Optional[str] = None
    entity_id: Optional[int] = None
    details: dict
    created_at: datetime
