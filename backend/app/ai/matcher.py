from typing import Any, Dict, List, Optional

from app.ai.embeddings import compute_semantic_similarity, compute_tfidf_cosine
from app.utils.text_utils import contains_phrase


def compute_experience_score(candidate_years: float, min_years: float, max_years: float) -> float:
    if min_years <= 0 and candidate_years >= 0:
        return 100.0 if candidate_years <= max_years + 3 else 85.0
    if candidate_years >= min_years:
        if candidate_years <= max_years + 2:
            return 100.0
        # Slight penalty for significant overqualification
        return max(70.0, 100.0 - (candidate_years - (max_years + 2)) * 4.0)
    gap = min_years - candidate_years
    return round(max(15.0, 100.0 - gap * 22.0), 1)


def compute_job_match(
    resume_text: str,
    resume_skills: List[str],
    candidate_years: float,
    job_title: str,
    job_description: str,
    job_requirements: Optional[str],
    job_skills: List[Dict[str, Any]],
    experience_min: float,
    experience_max: float,
) -> Dict[str, Any]:
    job_doc = f"{job_title}\n{job_description}\n{job_requirements or ''}\n" + " ".join(
        s["skill_name"] for s in job_skills
    )

    tfidf_raw = compute_tfidf_cosine(resume_text, job_doc)
    semantic_raw, semantic_backend = compute_semantic_similarity(resume_text, job_doc)

    # Calibrate cosine scores onto intuitive 0-100 scale
    tfidf_score = round(min(100.0, tfidf_raw * 185.0), 1)
    semantic_score = round(min(100.0, semantic_raw * 130.0), 1)

    resume_skill_set = {s.lower() for s in resume_skills}
    resume_text_lower = resume_text.lower()

    matched_skills: List[str] = []
    missing_skills: List[str] = []
    total_weight = 0.0
    matched_weight = 0.0

    for js in job_skills:
        name = js["skill_name"]
        weight = float(js.get("weight", 1.0)) * (1.25 if js.get("is_required", True) else 0.7)
        total_weight += weight
        if name.lower() in resume_skill_set or contains_phrase(resume_text_lower, name):
            matched_skills.append(name)
            matched_weight += weight
        else:
            missing_skills.append(name)

    if total_weight > 0:
        skill_match_score = round((matched_weight / total_weight) * 100.0, 1)
    else:
        skill_match_score = round((tfidf_score + semantic_score) / 2.0, 1)

    experience_score = round(compute_experience_score(candidate_years, experience_min, experience_max), 1)

    overall_score = round(
        0.40 * skill_match_score
        + 0.25 * tfidf_score
        + 0.20 * semantic_score
        + 0.15 * experience_score,
        1,
    )

    matched_str = ", ".join(matched_skills[:5]) if matched_skills else "no direct skill tags"
    missing_str = ", ".join(missing_skills[:4]) if missing_skills else "none"
    explanation = (
        f"Overall {overall_score}% match combining skill overlap ({skill_match_score}%, weight 40%), "
        f"TF-IDF relevance ({tfidf_score}%, weight 25%), semantic similarity ({semantic_score}%, "
        f"weight 20%, {semantic_backend}), and experience fit ({experience_score}%, weight 15%). "
        f"Matched: {matched_str}. Missing: {missing_str}."
    )

    return {
        "overall_score": overall_score,
        "tfidf_score": tfidf_score,
        "semantic_score": semantic_score,
        "skill_match_score": skill_match_score,
        "experience_score": experience_score,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "explanation": explanation,
        "algorithm_version": f"hybrid-v1 ({semantic_backend})",
    }
