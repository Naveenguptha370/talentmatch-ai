from datetime import datetime, timedelta, timezone
from sqlalchemy import select
from app.models.auth import PasswordResetToken


def test_expired_reset_token_rejected(client, db_session):
    client.post("/api/auth/register", json={
        "email": "exp@test.ai", "password": "Password123", "full_name": "Exp User", "role": "candidate"
    })
    tok = client.post("/api/auth/forgot-password", json={"email": "exp@test.ai"}).json()["dev_reset_token"]
    rec = db_session.scalar(select(PasswordResetToken))
    rec.expires_at = datetime.now(timezone.utc) - timedelta(minutes=1)
    db_session.commit()
    resp = client.post("/api/auth/reset-password", json={"token": tok, "new_password": "NewPassword99"})
    assert resp.status_code == 400
