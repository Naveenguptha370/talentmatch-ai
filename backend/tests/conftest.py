import os
import tempfile
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker

# Configure test environment before importing app modules
_tmp_dir = Path(tempfile.mkdtemp(prefix="tm_test_"))
os.environ["ENVIRONMENT"] = "test"
os.environ["DATABASE_URL"] = f"sqlite:///{(_tmp_dir / 'test.db').as_posix()}"
os.environ["UPLOAD_DIR"] = str(_tmp_dir / "uploads")
os.environ["RATE_LIMIT_AUTH_PER_MINUTE"] = "200"
os.environ["RATE_LIMIT_UPLOAD_PER_MINUTE"] = "200"

from app.core.rate_limit import rate_limiter
from app.core.security import hash_password
from app.database.session import get_db
from app.main import app
from app.models import Base, Recruiter, User, UserProfile

engine = create_engine(
    os.environ["DATABASE_URL"],
    connect_args={"check_same_thread": False},
    future=True,
)


@event.listens_for(engine, "connect")
def _fk_pragma(dbapi_conn, _rec):
    cur = dbapi_conn.cursor()
    cur.execute("PRAGMA foreign_keys=ON")
    cur.close()


TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, future=True)


def _override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    rate_limiter.reset()
    app.dependency_overrides[get_db] = _override_get_db
    yield
    app.dependency_overrides.clear()


@pytest.fixture()
def db_session():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture()
def client():
    with TestClient(app) as c:
        yield c


@pytest.fixture()
def admin_user(db_session):
    u = User(
        email="admin@test.ai",
        hashed_password=hash_password("Admin@1234"),
        full_name="Test Admin",
        role="admin",
        is_active=True,
        is_verified=True,
    )
    db_session.add(u)
    db_session.flush()
    db_session.add(UserProfile(user_id=u.id))
    db_session.commit()
    return u


def register_and_headers(client: TestClient, email: str, password: str, full_name: str, role: str = "candidate", company_name: str | None = None):
    payload = {"email": email, "password": password, "full_name": full_name, "role": role}
    if company_name:
        payload["company_name"] = company_name
    resp = client.post("/api/auth/register", json=payload)
    assert resp.status_code == 201, resp.text
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}, resp.json()["user"]
