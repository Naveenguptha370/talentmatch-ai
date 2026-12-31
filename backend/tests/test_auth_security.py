from sqlalchemy import select
from app.models.user import User


def test_inactive_user_blocked_from_login_and_refresh(client, db_session):
    reg = client.post("/api/auth/register", json={
        "email": "suspend@test.ai", "password": "Password123", "full_name": "Suspend Me", "role": "candidate"
    })
    assert reg.status_code == 201
    user = db_session.scalar(select(User).where(User.email == "suspend@test.ai"))
    user.is_active = False
    db_session.commit()
    assert client.post("/api/auth/login", json={"email": "suspend@test.ai", "password": "Password123"}).status_code == 403
    assert client.post("/api/auth/refresh").status_code == 401
