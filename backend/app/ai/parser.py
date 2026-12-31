import io
import re
from datetime import datetime
from typing import Any, Dict, List, Tuple

import docx
import pymupdf

from app.ai.taxonomy import SKILL_TAXONOMY
from app.utils.text_utils import contains_phrase, normalize_whitespace

SECTION_HEADERS = {
    "summary": ["summary", "professional summary", "profile", "objective", "about me", "career summary"],
    "skills": ["skills", "technical skills", "core competencies", "technologies", "tech stack", "key skills"],
    "experience": [
        "experience", "work experience", "professional experience", "employment history",
        "employment", "career history", "internships",
    ],
    "education": ["education", "academic background", "academics", "qualifications"],
    "projects": ["projects", "key projects", "personal projects", "selected projects", "academic projects"],
    "certifications": ["certifications", "certificates", "licenses", "certifications & licenses", "awards"],
}

DEGREE_KEYWORDS = [
    "b.tech", "btech", "b.e.", "bachelor", "b.s.", "bsc", "b.sc", "b.a.", "m.tech", "mtech",
    "master", "m.s.", "msc", "m.sc", "m.a.", "mba", "ph.d", "phd", "doctorate", "associate degree",
    "diploma",
]


def extract_text_from_bytes(content: bytes, file_type: str) -> str:
    """Extract plain text from PDF (PyMuPDF) or DOCX (python-docx) bytes."""
    if file_type == "pdf":
        parts: List[str] = []
        with pymupdf.open(stream=content, filetype="pdf") as doc:
            for page in doc:
                parts.append(page.get_text("text"))
        return normalize_whitespace("\n".join(parts))

    if file_type == "docx":
        document = docx.Document(io.BytesIO(content))
        parts = [p.text for p in document.paragraphs if p.text and p.text.strip()]
        for table in document.tables:
            for row in table.rows:
                row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
                if row_text:
                    parts.append(row_text)
        return normalize_whitespace("\n".join(parts))

    raise ValueError(f"Unsupported file type: {file_type}")


def extract_contact_info(text: str) -> Dict[str, Any]:
    email_match = re.search(r"[\w.+-]+@[\w-]+\.[\w.-]+", text)
    phone_match = re.search(r"(?:\+?\d{1,3}[\s.-]?)?(?:\(?\d{3}\)?[\s.-]?)\d{3}[\s.-]?\d{4}", text)
    linkedin_match = re.search(r"(?:https?://)?(?:www\.)?linkedin\.com/in/[\w-]+", text, re.IGNORECASE)
    github_match = re.search(r"(?:https?://)?(?:www\.)?github\.com/[\w-]+", text, re.IGNORECASE)
    urls = re.findall(r"https?://[\w./?=#%&-]+", text)
    portfolio = next(
        (u for u in urls if "linkedin.com" not in u.lower() and "github.com" not in u.lower()),
        None,
    )
    first_lines = [ln.strip() for ln in text.splitlines() if ln.strip()][:3]
    name_guess = None
    for ln in first_lines:
        if "@" not in ln and not re.search(r"\d{4}", ln) and 2 <= len(ln.split()) <= 5 and len(ln) <= 60:
            name_guess = ln
            break

    return {
        "name": name_guess,
        "email": email_match.group(0) if email_match else None,
        "phone": phone_match.group(0).strip() if phone_match else None,
        "linkedin": linkedin_match.group(0) if linkedin_match else None,
        "github": github_match.group(0) if github_match else None,
        "portfolio": portfolio,
    }


def split_sections(text: str) -> Dict[str, str]:
    sections: Dict[str, List[str]] = {"header": []}
    current = "header"

    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        cleaned = re.sub(r"[:\-–—_]+$", "", line).strip().lower()
        matched_section = None
        if len(cleaned) <= 45:
            for section, aliases in SECTION_HEADERS.items():
                if cleaned in aliases:
                    matched_section = section
                    break
        if matched_section:
            current = matched_section
            sections.setdefault(current, [])
        else:
            sections.setdefault(current, []).append(line)

    return {k: "\n".join(v).strip() for k, v in sections.items() if v}


def extract_skills_with_metadata(text: str, sections: Dict[str, str]) -> List[Dict[str, Any]]:
    text_lower = text.lower()
    section_lowers = {name: content.lower() for name, content in sections.items()}
    found: List[Dict[str, Any]] = []

    for canonical, (category, aliases) in SKILL_TAXONOMY.items():
        candidates = [canonical.lower()] + [a.lower() for a in aliases]
        matched = False
        source_section = "body"
        confidence = 0.85

        for cand in candidates:
            # Handle short ambiguous tokens like 'R' carefully
            if len(cand) == 1:
                if re.search(rf"\b{re.escape(cand)}\b", text):
                    matched = True
                    confidence = 0.65
            elif contains_phrase(text_lower, cand):
                matched = True
                confidence = 0.96 if cand == canonical.lower() else 0.90
            if matched:
                for sec_name in ("skills", "experience", "projects", "certifications", "summary", "education"):
                    if sec_name in section_lowers and contains_phrase(section_lowers[sec_name], cand):
                        source_section = sec_name
                        break
                break

        if matched:
            found.append(
                {
                    "skill_name": canonical,
                    "category": category,
                    "confidence": round(confidence, 2),
                    "source_section": source_section,
                }
            )

    found.sort(key=lambda s: (s["category"] == "soft", s["skill_name"].lower()))
    return found


def estimate_years_experience(text: str, experience_text: str) -> float:
    target = experience_text or text
    # 1. Explicit mentions like "5+ years of experience"
    explicit = re.findall(r"(\d+(?:\.\d+)?)\s*\+?\s*(?:years?|yrs?)\s+(?:of\s+)?(?:experience|exp)", text.lower())
    explicit_max = max((float(x) for x in explicit), default=0.0)

    # 2. Year ranges like "2020 - 2024" or "2021 - Present"
    current_year = datetime.utcnow().year
    ranges: List[Tuple[int, int]] = []
    for start_s, end_s in re.findall(r"\b(20\d{2}|19\d{2})\s*[-–—to]+\s*(present|current|now|20\d{2}|19\d{2})\b", target.lower()):
        start = int(start_s)
        end = current_year if end_s in {"present", "current", "now"} else int(end_s)
        if 1980 <= start <= current_year and start <= end <= current_year + 1:
            ranges.append((start, end))

    merged_years = 0.0
    if ranges:
        ranges.sort()
        cur_s, cur_e = ranges[0]
        for s, e in ranges[1:]:
            if s <= cur_e:
                cur_e = max(cur_e, e)
            else:
                merged_years += max(0.5, cur_e - cur_s)
                cur_s, cur_e = s, e
        merged_years += max(0.5, cur_e - cur_s)

    return round(min(40.0, max(explicit_max, merged_years)), 1)


def extract_education(section_text: str, full_text: str) -> List[Dict[str, str]]:
    source = section_text or full_text
    entries: List[Dict[str, str]] = []
    for line in source.splitlines():
        ln = line.strip()
        if not ln:
            continue
        low = ln.lower()
        if any(k in low for k in DEGREE_KEYWORDS) or any(
            u in low for u in ("university", "institute", "college", "school of")
        ):
            year_match = re.search(r"\b(19\d{2}|20\d{2})\b", ln)
            entries.append({"entry": ln, "year": year_match.group(1) if year_match else ""})
        if len(entries) >= 6:
            break
    return entries


def extract_experience(section_text: str) -> List[str]:
    if not section_text:
        return []
    lines = [ln.strip(" •-*·\t") for ln in section_text.splitlines() if ln.strip()]
    return lines[:20]


def extract_projects(section_text: str) -> List[str]:
    if not section_text:
        return []
    lines = [ln.strip(" •-*·\t") for ln in section_text.splitlines() if ln.strip()]
    return lines[:12]


def extract_certifications(section_text: str) -> List[str]:
    if not section_text:
        return []
    lines = [ln.strip(" •-*·\t") for ln in section_text.splitlines() if ln.strip()]
    return lines[:10]


def parse_resume(content: bytes, file_type: str) -> Tuple[str, Dict[str, Any], List[Dict[str, Any]]]:
    raw_text = extract_text_from_bytes(content, file_type)
    sections = split_sections(raw_text)
    contact = extract_contact_info(raw_text)
    skills = extract_skills_with_metadata(raw_text, sections)
    years = estimate_years_experience(raw_text, sections.get("experience", ""))

    parsed: Dict[str, Any] = {
        "contact": contact,
        "summary": sections.get("summary", ""),
        "education": extract_education(sections.get("education", ""), raw_text),
        "experience": extract_experience(sections.get("experience", "")),
        "projects": extract_projects(sections.get("projects", "")),
        "certifications": extract_certifications(sections.get("certifications", "")),
        "sections_detected": [k for k in sections.keys() if k != "header"],
        "estimated_years_experience": years,
        "word_count": len(raw_text.split()),
        "skills_summary": {
            "technical": [s["skill_name"] for s in skills if s["category"] != "soft"],
            "soft": [s["skill_name"] for s in skills if s["category"] == "soft"],
        },
    }
    return raw_text, parsed, skills
