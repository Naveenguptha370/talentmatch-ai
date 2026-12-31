from typing import Any, Dict, List, Optional
import httpx

from app.core.config import settings

NON_FABRICATION_NOTICE = (
    "These recommendations are grounded strictly in the skills, experience, and education detected in your "
    "uploaded resume. Never add skills, metrics, degrees, or employers you do not genuinely have."
)


def _build_local_suggestions(
    parsed_data: Dict[str, Any],
    extracted_skills: List[str],
    job_title: Optional[str],
    job_missing_skills: Optional[List[str]],
    job_matched_skills: Optional[List[str]],
) -> Dict[str, Any]:
    years = float(parsed_data.get("estimated_years_experience", 0.0))
    top_skills = extracted_skills[:6]
    experience_lines = parsed_data.get("experience", [])
    projects = parsed_data.get("projects", [])

    role_phrase = f"targeting {job_title} roles" if job_title else "ready to contribute to high-impact engineering teams"
    if top_skills:
        skill_phrase = ", ".join(top_skills[:4])
        exp_phrase = f"{years:.1f}+ years of hands-on experience" if years >= 1 else "project and practical experience"
        summary_suggestion = (
            f"Detail-oriented professional with {exp_phrase} in {skill_phrase}, {role_phrase}. "
            f"Fill in one concrete, truthful outcome from your past work or projects to anchor this summary."
        )
    else:
        summary_suggestion = (
            f"Dedicated candidate {role_phrase}. Add a 2-sentence summary highlighting the actual languages, "
            f"tools, and real project outcomes you have delivered."
        )

    missing_kw = list(job_missing_skills or [])
    if not missing_kw:
        for kw in ("Git", "CI/CD", "Unit Testing", "Docker", "REST API", "SQL"):
            if kw not in extracted_skills:
                missing_kw.append(kw)
        missing_kw = missing_kw[:5]

    experience_tips: List[str] = []
    if experience_lines:
        sample = experience_lines[0][:100]
        experience_tips.append(
            f"Consider tightening bullets like '{sample}...' using the Action + Tool + Verified Result pattern."
        )
    experience_tips.extend([
        "Replace passive phrases ('responsible for', 'worked on') with accurate action verbs ('Built', 'Optimized', 'Designed').",
        "Only add numbers or percentages that you can verify from your actual project or work history.",
    ])

    project_recs: List[str] = []
    if job_missing_skills:
        project_recs.append(
            f"To authentically build exposure to {', '.join(job_missing_skills[:3])}, create a small portfolio project "
            f"with tests and documentation before listing those skills on your resume."
        )
    if len(projects) < 2:
        project_recs.append(
            "Highlight 2–3 real projects specifying your exact role, tech stack used, and repository/demo link."
        )
    else:
        project_recs.append(
            "Lead each project description with the problem solved and link to verified code or live demos."
        )

    skill_recs = [
        f"Keep your verified matched skills prominent: {', '.join((job_matched_skills or top_skills)[:5]) or 'add core technical skills'}."
    ]
    if missing_kw:
        skill_recs.append(
            f"Learning or documenting genuine hands-on work with {', '.join(missing_kw[:3])} can strengthen alignment."
        )

    return {
        "provider": "local-nlp",
        "non_fabrication_notice": NON_FABRICATION_NOTICE,
        "summary_suggestion": summary_suggestion,
        "missing_keywords": missing_kw,
        "skill_recommendations": skill_recs,
        "project_recommendations": project_recs,
        "experience_improvements": experience_tips,
        "job_tailoring_checklist": [
            "Mirror exact terminology from the job posting for skills you genuinely possess.",
            "Order your top 5 relevant skills near the top of the Skills section.",
            "Move the most role-relevant experience or project bullets first.",
            "Verify every claim, metric, date, and certification is 100% accurate.",
        ],
    }


async def generate_improvement_suggestions(
    raw_text: str,
    parsed_data: Dict[str, Any],
    extracted_skills: List[str],
    job_title: Optional[str] = None,
    job_description: Optional[str] = None,
    job_missing_skills: Optional[List[str]] = None,
    job_matched_skills: Optional[List[str]] = None,
) -> Dict[str, Any]:
    local_result = _build_local_suggestions(
        parsed_data, extracted_skills, job_title, job_missing_skills, job_matched_skills
    )

    if not settings.OPENAI_API_KEY:
        return local_result

    # Optional LLM refinement strictly constrained not to fabricate facts
    try:
        prompt = (
            "You are a resume coach. Do NOT fabricate any experience, education, metrics, or skills "
            "not present in the resume below. Give 1 concise 2-sentence professional summary template "
            "using only verified skills.\n\n"
            f"Target role: {job_title or 'Software/Tech Role'}\n"
            f"Verified skills: {', '.join(extracted_skills[:12])}\n"
            f"Resume excerpt: {raw_text[:1500]}"
        )
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.post(
                "https://api.openai.com/v1/chat/completions",
                headers={"Authorization": f"Bearer {settings.OPENAI_API_KEY}"},
                json={
                    "model": settings.LLM_MODEL,
                    "messages": [{"role": "user", "content": prompt}],
                    "temperature": 0.3,
                    "max_tokens": 180,
                },
            )
            if resp.status_code == 200:
                text = resp.json()["choices"][0]["message"]["content"].strip()
                if text:
                    local_result["summary_suggestion"] = text
                    local_result["provider"] = f"openai:{settings.LLM_MODEL}"
    except Exception:
        pass

    return local_result
