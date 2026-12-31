from sqlalchemy import func, select
from app.database.seed import seed_database
from app.models.job import Job
from app.models.user import User


def test_seed_runs_idempotently(db_session):
    seed_database(db_session)
    u1 = db_session.scalar(select(func.count(User.id)))
    j1 = db_session.scalar(select(func.count(Job.id)))
    seed_database(db_session)
    u2 = db_session.scalar(select(func.count(User.id)))
    j2 = db_session.scalar(select(func.count(Job.id)))
    assert u1 == u2 == 3
    assert j1 == j2 == 8
