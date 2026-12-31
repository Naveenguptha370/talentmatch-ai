from datetime import datetime, timedelta, timezone
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ai.analyzer import analyze_resume
from app.ai.matcher import compute_job_match
from app.ai.parser import extract_skills_with_metadata, split_sections
from app.core.security import hash_password
from app.models.application import Application
from app.models.job import Job, JobMatch, JobSkill
from app.models.resume import ExtractedSkill, Resume, ResumeAnalysis
from app.models.system import ActivityLog, Notification
from app.models.user import Recruiter, User, UserProfile


DEMO_JOBS = [
    {
        "title": "Senior Full-Stack Engineer (React + FastAPI)",
        "company": "Northstar Cloud",
        "location": "San Francisco, CA",
        "is_remote": True,
        "employment_type": "full-time",
        "experience_min": 3.0,
        "experience_max": 7.0,
        "salary_min": 145000,
        "salary_max": 185000,
        "description": (
            "Build modern SaaS workflow tools with React, TypeScript, Tailwind CSS, and FastAPI. "
            "Design clean REST APIs backed by PostgreSQL, automate CI/CD pipelines with GitHub Actions, "
            "and collaborate closely with product and design leads."
        ),
        "requirements": "3+ years building full-stack web apps with React, TypeScript, Python, FastAPI, SQL, Docker, and Git.",
        "skills": ["React", "TypeScript", "Python", "FastAPI", "PostgreSQL", "Docker", "REST API", "Git", "CI/CD", "Tailwind CSS"],
    },
    {
        "title": "Applied AI / NLP Engineer",
        "company": "Lumina Intelligence",
        "location": "New York, NY",
        "is_remote": True,
        "employment_type": "full-time",
        "experience_min": 2.0,
        "experience_max": 6.0,
        "salary_min": 155000,
        "salary_max": 205000,
        "description": (
            "Design document understanding and semantic search systems using Python, Scikit-learn, spaCy, "
            "Sentence Transformers, and LLMs. Evaluate model relevance, deploy containerized inference APIs, "
            "and communicate findings to stakeholders."
        ),
        "requirements": "Strong background in Python, NLP, Machine Learning, Scikit-learn, PyTorch, FastAPI, and Docker.",
        "skills": ["Python", "NLP", "Machine Learning", "Scikit-learn", "spaCy", "Sentence Transformers", "PyTorch", "LLMs", "FastAPI", "Docker"],
    },
    {
        "title": "Frontend Product Engineer",
        "company": "Linearis Labs",
        "location": "Austin, TX",
        "is_remote": True,
        "employment_type": "full-time",
        "experience_min": 2.0,
        "experience_max": 5.0,
        "salary_min": 125000,
        "salary_max": 160000,
        "description": (
            "Craft ultra-responsive, accessible SaaS dashboards using React, TypeScript, Vite, Tailwind CSS, "
            "and Framer Motion. Integrate interactive data visualizations and uphold strict testing quality with Vitest and Playwright."
        ),
        "requirements": "Experience with React, TypeScript, Tailwind CSS, Accessibility, Vitest, Playwright, and REST APIs.",
        "skills": ["React", "TypeScript", "Tailwind CSS", "Vite", "Framer Motion", "Accessibility", "Vitest", "Playwright", "Responsive Design", "Git"],
    },
    {
        "title": "Backend Python Developer",
        "company": "FinBridge Systems",
        "location": "Bengaluru, India",
        "is_remote": False,
        "employment_type": "full-time",
        "experience_min": 2.0,
        "experience_max": 5.0,
        "salary_min": 95000,
        "salary_max": 130000,
        "description": (
            "Develop resilient backend microservices using Python, FastAPI, SQLAlchemy, Pydantic, and PostgreSQL. "
            "Implement JWT/OAuth security, caching with Redis, and automated unit tests using Pytest."
        ),
        "requirements": "Python, FastAPI, SQLAlchemy, SQL, PostgreSQL, Redis, JWT, Pytest, Docker.",
        "skills": ["Python", "FastAPI", "SQLAlchemy", "Pydantic", "PostgreSQL", "Redis", "JWT", "Pytest", "Docker", "Microservices"],
    },
    {
        "title": "Data Science & Analytics Engineer",
        "company": "MetricWave Analytics",
        "location": "London, UK",
        "is_remote": True,
        "employment_type": "full-time",
        "experience_min": 1.0,
        "experience_max": 4.0,
        "salary_min": 100000,
        "salary_max": 135000,
        "description": (
            "Build clean ETL pipelines, perform statistical analysis and A/B testing, and deliver interactive "
            "executive dashboards using Python, SQL, Pandas, NumPy, Scikit-learn, and Data Visualization tools."
        ),
        "requirements": "Python, SQL, Pandas, NumPy, Machine Learning, Statistics, ETL, Data Visualization, Communication.",
        "skills": ["Python", "SQL", "Pandas", "NumPy", "Scikit-learn", "Statistics", "ETL", "A/B Testing", "Data Visualization", "Communication"],
    },
    {
        "title": "Cloud & DevOps Engineer",
        "company": "Skyward Infra",
        "location": "Seattle, WA",
        "is_remote": True,
        "employment_type": "full-time",
        "experience_min": 3.0,
        "experience_max": 8.0,
        "salary_min": 140000,
        "salary_max": 180000,
        "description": (
            "Manage multi-region Kubernetes clusters on AWS and GCP, author Terraform modules, maintain CI/CD "
            "automation, and monitor production reliability with Prometheus and Grafana."
        ),
        "requirements": "AWS, Docker, Kubernetes, Terraform, CI/CD, Linux, Python, Bash, Prometheus, Grafana.",
        "skills": ["AWS", "GCP", "Docker", "Kubernetes", "Terraform", "CI/CD", "Linux", "Python", "Prometheus", "Grafana"],
    },
    {
        "title": "Machine Learning Intern",
        "company": "Lumina Intelligence",
        "location": "Remote",
        "is_remote": True,
        "employment_type": "internship",
        "experience_min": 0.0,
        "experience_max": 1.0,
        "salary_min": 42000,
        "salary_max": 60000,
        "description": (
            "Work alongside applied researchers to evaluate NLP pipelines, clean training datasets, and build "
            "reproducible experiments with Python, Pandas, Scikit-learn, and Git."
        ),
        "requirements": "Coursework or projects in Python, Machine Learning, NLP, Pandas, NumPy, and Git.",
        "skills": ["Python", "Machine Learning", "NLP", "Pandas", "NumPy", "Git", "Problem Solving"],
    },
    {
        "title": "Technical Solutions Contract Specialist",
        "company": "Northstar Cloud",
        "location": "Toronto, Canada",
        "is_remote": True,
        "employment_type": "contract",
        "experience_min": 2.0,
        "experience_max": 6.0,
        "salary_min": 110000,
        "salary_max": 145000,
        "description": (
            "Partner with enterprise engineering teams to integrate REST APIs, troubleshoot deployments, and "
            "deliver clear technical documentation and Agile onboarding workshops."
        ),
        "requirements": "Strong Communication, REST API, Python, JavaScript, Docker, SQL, Agile, Problem Solving.",
        "skills": ["Communication", "REST API", "Python", "JavaScript", "Docker", "SQL", "Agile", "Problem Solving", "Collaboration"],
    },
]

SAMPLE_RESUME_TEXT = """Maya Patel
maya.patel@example.com | +1 (415) 555-0192 | linkedin.com/in/mayapatel | github.com/mayapatel

Professional Summary
Full-stack software engineer with 4 years of experience building scalable web applications and applied NLP services using Python, FastAPI, React, TypeScript, and PostgreSQL.

Skills
Python, TypeScript, JavaScript, React, Tailwind CSS, FastAPI, SQLAlchemy, Pydantic, PostgreSQL, SQLite, Docker, Git, CI/CD, REST API, JWT, Machine Learning, NLP, Scikit-learn, Pytest, Agile, Communication, Problem Solving, Collaboration

Work Experience
Senior Software Engineer | Apex Digital | 2023 - Present
- Architected FastAPI microservices and React TypeScript dashboards supporting 45,000+ monthly active users.
- Optimized SQL queries and Redis caching, reducing p95 API latency by 38%.
- Automated CI/CD test pipelines with GitHub Actions and Pytest, cutting regression defects by 30%.

Software Engineer | BrightPath Labs | 2021 - 2023
- Built REST APIs with Python, SQLAlchemy, and PostgreSQL for candidate workflow automation.
- Implemented TF-IDF document search and NLP keyword extraction using Scikit-learn.
- Collaborated with product designers in Agile sprints to launch accessible UI components.

Education
B.S. in Computer Science, University of California, Davis, 2021

Projects
ResumeInsight Engine - Open-source PDF/DOCX text extractor and similarity matcher built with Python, FastAPI, and React.

Certifications
AWS Certified Cloud Practitioner, 2024
"""


def seed_database(db: Session) -> None:
    """Idempotently seed demo users, recruiter, jobs, sample resume, matches, and applications."""
    if db.scalar(select(User).where(User.email == "admin@talentmatch.ai")):
        return

    now = datetime.now(timezone.utc)

    admin = User(
        email="admin@talentmatch.ai",
        hashed_password=hash_password("Admin@1234"),
        full_name="Platform Administrator",
        role="admin",
        is_active=True,
        is_verified=True,
    )
    recruiter_user = User(
        email="recruiter@talentmatch.ai",
        hashed_password=hash_password("Recruiter@1234"),
        full_name="Alex Rivera",
        role="recruiter",
        is_active=True,
        is_verified=True,
    )
    candidate_user = User(
        email="candidate@talentmatch.ai",
        hashed_password=hash_password("Candidate@1234"),
        full_name="Maya Patel",
        role="candidate",
        is_active=True,
        is_verified=True,
    )
    db.add_all([admin, recruiter_user, candidate_user])
    db.flush()

    db.add_all([
        UserProfile(user_id=admin.id, headline="Platform Admin", location="Global"),
        UserProfile(
            user_id=recruiter_user.id,
            headline="Senior Technical Recruiter",
            location="San Francisco, CA",
            years_experience=6.0,
        ),
        UserProfile(
            user_id=candidate_user.id,
            headline="Full-Stack & Applied AI Engineer",
            bio="Building fast, reliable web apps and practical NLP systems.",
            location="San Francisco, CA",
            linkedin_url="https://linkedin.com/in/mayapatel",
            github_url="https://github.com/mayapatel",
            years_experience=4.0,
            preferred_locations="San Francisco, Remote",
            preferred_job_types="full-time",
        ),
    ])

    recruiter = Recruiter(
        user_id=recruiter_user.id,
        company_name="Northstar Cloud",
        company_website="https://northstar.example.com",
        company_description="Modern cloud platform powering intelligent developer workflows.",
        department="Engineering Talent",
        is_verified=True,
    )
    db.add(recruiter)
    db.flush()

    created_jobs = []
    for idx, jdata in enumerate(DEMO_JOBS):
        job = Job(
            recruiter_id=recruiter.id,
            title=jdata["title"],
            company=jdata["company"],
            description=jdata["description"],
            requirements=jdata["requirements"],
            location=jdata["location"],
            is_remote=jdata["is_remote"],
            employment_type=jdata["employment_type"],
            experience_min=jdata["experience_min"],
            experience_max=jdata["experience_max"],
            salary_min=jdata["salary_min"],
            salary_max=jdata["salary_max"],
            currency="USD",
            is_active=True,
            posted_date=now - timedelta(days=idx * 2),
            application_deadline=now + timedelta(days=45 - idx * 2),
        )
        db.add(job)
        db.flush()
        for s_idx, sk in enumerate(jdata["skills"]):
            db.add(
                JobSkill(
                    job_id=job.id,
                    skill_name=sk,
                    is_required=s_idx < 6,
                    weight=1.3 if s_idx < 3 else 1.0,
                )
            )
        created_jobs.append((job, jdata["skills"]))

    # Seed a realistic candidate resume (stored_filename is synthetic marker for demo text)
    sections = split_sections(SAMPLE_RESUME_TEXT)
    skills_meta = extract_skills_with_metadata(SAMPLE_RESUME_TEXT, sections)
    parsed = {
        "contact": {
            "name": "Maya Patel",
            "email": "maya.patel@example.com",
            "phone": "+1 (415) 555-0192",
            "linkedin": "linkedin.com/in/mayapatel",
            "github": "github.com/mayapatel",
            "portfolio": None,
        },
        "summary": sections.get("summary", ""),
        "education": [{"entry": "B.S. in Computer Science, University of California, Davis, 2021", "year": "2021"}],
        "experience": [ln.strip(" -") for ln in sections.get("experience", "").splitlines() if ln.strip()],
        "projects": [ln.strip(" -") for ln in sections.get("projects", "").splitlines() if ln.strip()],
        "certifications": ["AWS Certified Cloud Practitioner, 2024"],
        "sections_detected": [k for k in sections.keys() if k != "header"],
        "estimated_years_experience": 4.0,
        "word_count": len(SAMPLE_RESUME_TEXT.split()),
        "skills_summary": {
            "technical": [s["skill_name"] for s in skills_meta if s["category"] != "soft"],
            "soft": [s["skill_name"] for s in skills_meta if s["category"] == "soft"],
        },
    }
    resume = Resume(
        user_id=candidate_user.id,
        original_filename="Maya_Patel_Resume_Demo.pdf",
        stored_filename="demo_seed_maya_patel.pdf",
        file_type="pdf",
        file_size_bytes=len(SAMPLE_RESUME_TEXT.encode("utf-8")),
        raw_text=SAMPLE_RESUME_TEXT,
        parsed_data=parsed,
        is_primary=True,
    )
    db.add(resume)
    db.flush()

    for sm in skills_meta:
        db.add(
            ExtractedSkill(
                resume_id=resume.id,
                skill_name=sm["skill_name"],
                category=sm["category"],
                confidence=sm["confidence"],
                source_section=sm["source_section"],
            )
        )

    analysis_res = analyze_resume(SAMPLE_RESUME_TEXT, parsed, skills_meta)
    db.add(ResumeAnalysis(resume_id=resume.id, analyzed_at=now, **analysis_res))

    skill_names = [s["skill_name"] for s in skills_meta]
    top_match_map = {}
    for job, jskills in created_jobs:
        match_data = compute_job_match(
            resume_text=SAMPLE_RESUME_TEXT,
            resume_skills=skill_names,
            candidate_years=4.0,
            job_title=job.title,
            job_description=job.description,
            job_requirements=job.requirements,
            job_skills=[{"skill_name": s, "is_required": idx < 6, "weight": 1.3 if idx < 3 else 1.0} for idx, s in enumerate(jskills)],
            experience_min=job.experience_min,
            experience_max=job.experience_max,
        )
        db.add(JobMatch(resume_id=resume.id, job_id=job.id, computed_at=now, **match_data))
        top_match_map[job.id] = match_data["overall_score"]

    # Seed two applications
    db.add(
        Application(
            job_id=created_jobs[0][0].id,
            candidate_id=candidate_user.id,
            resume_id=resume.id,
            status="shortlisted",
            match_score=top_match_map[created_jobs[0][0].id],
            cover_letter="Excited to bring 4 years of React, TypeScript, and FastAPI experience to Northstar Cloud.",
            recruiter_notes="Strong full-stack alignment and clean quantified impact.",
            applied_at=now - timedelta(days=3),
        )
    )
    db.add(
        Application(
            job_id=created_jobs[1][0].id,
            candidate_id=candidate_user.id,
            resume_id=resume.id,
            status="under_review",
            match_score=top_match_map[created_jobs[1][0].id],
            cover_letter="I enjoy building practical NLP pipelines and production FastAPI services.",
            applied_at=now - timedelta(days=1),
        )
    )

    db.add_all([
        Notification(
            user_id=candidate_user.id,
            title="Application shortlisted",
            message="Your application for Senior Full-Stack Engineer at Northstar Cloud was shortlisted.",
            notification_type="application",
            link="/applications",
        ),
        Notification(
            user_id=candidate_user.id,
            title="Resume analysis ready",
            message=f"Maya_Patel_Resume_Demo.pdf scored {analysis_res['overall_score']}/100 (heuristic estimate).",
            notification_type="resume",
            link=f"/resumes/{resume.id}",
        ),
        Notification(
            user_id=recruiter_user.id,
            title="New high-match candidate",
            message=f"Maya Patel applied for Senior Full-Stack Engineer ({top_match_map[created_jobs[0][0].id]}% match).",
            notification_type="recruiter",
            link="/recruiter/candidates",
        ),
        ActivityLog(
            user_id=candidate_user.id,
            action="resume.analyze",
            entity_type="resume",
            entity_id=resume.id,
            details={"overall_score": analysis_res["overall_score"]},
        ),
        ActivityLog(
            user_id=recruiter_user.id,
            action="job.create",
            entity_type="job",
            entity_id=created_jobs[0][0].id,
            details={"title": created_jobs[0][0].title},
        ),
    ])
    db.commit()
