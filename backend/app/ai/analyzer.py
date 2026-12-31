import re
from typing import Any, Dict, List, Optional

from app.ai.taxonomy import ACTION_VERBS, CORE_SECTIONS, RECOMMENDED_SOFT_SKILLS

ATS_DISCLAIMER = (
    "This score is a heuristic NLP estimate based on resume structure, extracted skills, "
    "quantified impact cues, and keyword coverage. It is NOT a guarantee of performance "
    "in any specific Applicant Tracking System (ATS) or hiring outcome."
)


def analyze_resume(
    raw_text: str,
    parsed_data: Dict[str, Any],
    extracted_skills: List[Dict[str, Any]],
    target_skills: Optional[List[str]] = None,
) -> Dict[str, Any]:
    text_lower = raw_text.lower()
    words = raw_text.split()
    word_count = len(words)

    tech_skills = [s["skill_name"] for s in extracted_skills if s["category"] != "soft"]
    soft_skills = [s["skill_name"] for s in extracted_skills if s["category"] == "soft"]
    sections_detected = set(parsed_data.get("sections_detected", []))
    contact = parsed_data.get("contact", {})
    education = parsed_data.get("education", [])
    experience = parsed_data.get("experience", [])
    projects = parsed_data.get("projects", [])
    certifications = parsed_data.get("certifications", [])
    years_exp = float(parsed_data.get("estimated_years_experience", 0.0))

    # 1. Skills score (0-100)
    tech_pts = min(70.0, len(tech_skills) * 7.5)
    soft_pts = min(30.0, len(soft_skills) * 8.0)
    skills_score = round(min(100.0, tech_pts + soft_pts), 1)

    # 2. Experience score (0-100)
    exp_lines_pts = min(40.0, len(experience) * 4.5)
    years_pts = min(25.0, years_exp * 5.0)
    verb_hits = sum(1 for v in ACTION_VERBS if re.search(rf"\b{v}\b", text_lower))
    verb_pts = min(15.0, verb_hits * 2.5)
    metric_hits = len(re.findall(r"\b\d+(?:\.\d+)?%|\$\d+[\d,]*[kmb]?|\b\d+x\b|\b\d+\+\s*(?:users|customers|requests|services|projects)", text_lower))
    metric_pts = min(20.0, metric_hits * 6.0)
    experience_score = round(min(100.0, exp_lines_pts + years_pts + verb_pts + metric_pts), 1)

    # 3. Education score (0-100)
    edu_score = 35.0 if "education" in sections_detected else 15.0
    if education:
        edu_score += min(45.0, len(education) * 25.0)
    if certifications:
        edu_score += min(20.0, len(certifications) * 10.0)
    education_score = round(min(100.0, edu_score), 1)

    # 4. Structure & Formatting score (0-100)
    present_core = [s for s in CORE_SECTIONS if s in sections_detected]
    structure_pts = (len(present_core) / len(CORE_SECTIONS)) * 55.0
    contact_fields = sum(1 for k in ("email", "phone", "linkedin", "github") if contact.get(k))
    structure_pts += contact_fields * 7.5
    if 250 <= word_count <= 950:
        structure_pts += 15.0
    elif 150 <= word_count <= 1300:
        structure_pts += 8.0
    structure_score = round(min(100.0, structure_pts), 1)

    # 5. Keyword relevance score (0-100)
    if target_skills:
        skill_lowers = {s["skill_name"].lower() for s in extracted_skills}
        hits = [ts for ts in target_skills if ts.lower() in skill_lowers or ts.lower() in text_lower]
        keyword_score = round(min(100.0, (len(hits) / max(1, len(target_skills))) * 100.0), 1)
        missing_skills = [ts for ts in target_skills if ts not in hits]
    else:
        keyword_density = len(extracted_skills) / max(1.0, word_count / 100.0)
        keyword_score = round(min(100.0, 30.0 + len(extracted_skills) * 4.5 + min(20.0, keyword_density * 4.0)), 1)
        baseline_missing = [s for s in RECOMMENDED_SOFT_SKILLS if s not in soft_skills]
        common_tech_missing = [
            s for s in ("Git", "Docker", "REST API", "SQL", "CI/CD", "Unit Testing")
            if s not in tech_skills
        ]
        missing_skills = (common_tech_missing[:4] + baseline_missing[:3])

    # 6. ATS indicators (0-100)
    ats_indicators = {
        "has_email": bool(contact.get("email")),
        "has_phone": bool(contact.get("phone")),
        "has_linkedin_or_github": bool(contact.get("linkedin") or contact.get("github")),
        "has_skills_section": "skills" in sections_detected,
        "has_experience_section": "experience" in sections_detected,
        "has_education_section": "education" in sections_detected,
        "optimal_length": 250 <= word_count <= 1000,
        "uses_action_verbs": verb_hits >= 3,
        "includes_quantified_metrics": metric_hits >= 2,
        "readable_text_extracted": word_count >= 100,
    }
    ats_score = round((sum(1 for v in ats_indicators.values() if v) / len(ats_indicators)) * 100.0, 1)

    overall_score = round(
        0.25 * skills_score
        + 0.25 * experience_score
        + 0.12 * education_score
        + 0.18 * keyword_score
        + 0.10 * structure_score
        + 0.10 * ats_score,
        1,
    )

    formatting_feedback: List[str] = []
    if word_count < 200:
        formatting_feedback.append("Resume appears brief (<200 words). Add concise project or experience bullets describing your real responsibilities.")
    elif word_count > 1100:
        formatting_feedback.append("Resume exceeds 1,100 words. Tighten older entries to keep key impact easy to scan in 1–2 pages.")
    else:
        formatting_feedback.append(f"Document length ({word_count} words) falls within a clean, recruiter-friendly range.")

    for sec in ("summary", "skills", "experience", "education"):
        if sec not in sections_detected:
            formatting_feedback.append(f"Consider adding a clearly labeled '{sec.title()}' heading for easier parsing.")
    if not contact.get("email"):
        formatting_feedback.append("No email address was detected — include a professional email near the top.")
    if not contact.get("phone"):
        formatting_feedback.append("No phone number was detected in the header.")
    if not (contact.get("linkedin") or contact.get("github")):
        formatting_feedback.append("Adding a LinkedIn or GitHub profile link helps recruiters validate your work.")

    suggestions: List[str] = []
    if metric_hits < 2:
        suggestions.append("Quantify outcomes where accurate (e.g., percentage speedups, latency reductions, user counts) without inventing numbers.")
    if verb_hits < 3:
        suggestions.append("Start experience bullets with strong action verbs such as 'Engineered', 'Automated', 'Designed', or 'Optimized'.")
    if not projects:
        suggestions.append("Add a Projects section highlighting real applications, GitHub repos, or coursework you built.")
    if not certifications:
        suggestions.append("Include relevant verified certifications if you hold any (cloud, security, data, or language credentials).")
    if len(soft_skills) < 2:
        suggestions.append("Demonstrate collaboration, problem solving, or communication through concrete examples in your existing experience.")
    if missing_skills:
        suggestions.append(f"If you already have experience with {', '.join(missing_skills[:4])}, make sure those keywords appear clearly.")
    if not suggestions:
        suggestions.append("Strong baseline resume! Tailor the top summary and skill order to each specific job posting.")

    summary_text = (
        f"Estimated overall score: {overall_score}/100 across {word_count} words, "
        f"{len(tech_skills)} technical/domain skills, and {len(soft_skills)} soft skills. "
        f"Estimated experience: {years_exp} year(s)."
    )

    return {
        "overall_score": overall_score,
        "skills_score": skills_score,
        "experience_score": experience_score,
        "education_score": education_score,
        "keyword_score": keyword_score,
        "ats_score": ats_score,
        "structure_score": structure_score,
        "estimated_years_experience": years_exp,
        "word_count": word_count,
        "summary_text": summary_text,
        "formatting_feedback": formatting_feedback,
        "missing_skills": missing_skills,
        "improvement_suggestions": suggestions,
        "ats_indicators": ats_indicators,
        "disclaimer": ATS_DISCLAIMER,
    }
