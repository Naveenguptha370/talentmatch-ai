from sqlalchemy import inspect


def test_all_fifteen_tables_exist(db_session):
    inspector = inspect(db_session.bind)
    tables = set(inspector.get_table_names())
    expected = {
        "users",
        "user_profiles",
        "resumes",
        "resume_analysis",
        "extracted_skills",
        "jobs",
        "job_skills",
        "job_matches",
        "applications",
        "recruiters",
        "notifications",
        "activity_logs",
        "saved_jobs",
        "password_reset_tokens",
        "refresh_tokens",
    }
    assert expected.issubset(tables), f"Missing tables: {expected - tables}"
    assert len(expected) == 15
