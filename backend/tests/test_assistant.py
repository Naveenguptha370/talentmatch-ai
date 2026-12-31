import pytest
from app.ai.assistant import generate_improvement_suggestions


@pytest.mark.asyncio
async def test_local_assistant_output():
    out = await generate_improvement_suggestions(
        raw_text="Python FastAPI SQL developer",
        parsed_data={"estimated_years_experience": 2.0, "experience": ["Built APIs"], "projects": []},
        extracted_skills=["Python", "FastAPI", "SQL"],
        job_title="Backend Engineer",
        job_missing_skills=["Docker"],
        job_matched_skills=["Python", "FastAPI"],
    )
    assert out["provider"] == "local-nlp"
    assert "never add" in out["non_fabrication_notice"].lower()
    assert "Docker" in out["missing_keywords"]
    assert len(out["job_tailoring_checklist"]) >= 3
