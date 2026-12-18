from pymongo.asynchronous.database import AsyncDatabase
from app.ai_engine.skill_catalog import SKILL_CATALOG
from app.models.collections import Collections, utc_now


BENCHMARK_JOBS = [
    {
        "title": "Full-Stack Software Engineer",
        "company": "Benchmark Role (Demo)",
        "category": "Full-Stack",
        "experience_level": "Entry Level / New Grad",
        "location": "Remote / Hybrid",
        "description": (
            "Build responsive web applications with React, Next.js, and TypeScript alongside "
            "REST APIs in Python/FastAPI or Node.js, backed by MongoDB or PostgreSQL with Docker and CI/CD."
        ),
        "required_skills": [
            {"name": "TypeScript", "weight": 1.6, "required": True},
            {"name": "React", "weight": 1.6, "required": True},
            {"name": "Next.js", "weight": 1.4, "required": True},
            {"name": "Python", "weight": 1.4, "required": True},
            {"name": "FastAPI", "weight": 1.2, "required": True},
            {"name": "MongoDB", "weight": 1.2, "required": True},
            {"name": "REST APIs", "weight": 1.3, "required": True},
            {"name": "Git & GitHub", "weight": 1.0, "required": True},
            {"name": "Docker", "weight": 0.9, "required": False},
            {"name": "Team Collaboration", "weight": 0.8, "required": False},
        ],
        "is_demo": True,
    },
    {
        "title": "Backend Engineer (Python & FastAPI)",
        "company": "Benchmark Role (Demo)",
        "category": "Backend",
        "experience_level": "Entry Level / New Grad",
        "location": "Bengaluru / Remote",
        "description": (
            "Design scalable REST APIs using Python and FastAPI, implement JWT authentication, "
            "optimize MongoDB and PostgreSQL queries, and maintain automated pytest suites."
        ),
        "required_skills": [
            {"name": "Python", "weight": 1.8, "required": True},
            {"name": "FastAPI", "weight": 1.7, "required": True},
            {"name": "REST APIs", "weight": 1.5, "required": True},
            {"name": "MongoDB", "weight": 1.3, "required": True},
            {"name": "PostgreSQL", "weight": 1.2, "required": True},
            {"name": "JWT Authentication", "weight": 1.2, "required": True},
            {"name": "Docker", "weight": 1.1, "required": True},
            {"name": "Automated Testing", "weight": 1.1, "required": True},
            {"name": "Redis", "weight": 0.8, "required": False},
            {"name": "System Design", "weight": 0.9, "required": False},
        ],
        "is_demo": True,
    },
    {
        "title": "AI / ML Engineer",
        "company": "Benchmark Role (Demo)",
        "category": "AI & Data",
        "experience_level": "Entry Level / New Grad",
        "location": "Hybrid",
        "description": (
            "Develop NLP and machine learning pipelines in Python using scikit-learn, PyTorch, "
            "Pandas, and FastAPI microservices to serve explainable AI models in production."
        ),
        "required_skills": [
            {"name": "Python", "weight": 1.8, "required": True},
            {"name": "Machine Learning", "weight": 1.7, "required": True},
            {"name": "NLP", "weight": 1.6, "required": True},
            {"name": "Pandas", "weight": 1.4, "required": True},
            {"name": "Deep Learning", "weight": 1.3, "required": True},
            {"name": "FastAPI", "weight": 1.1, "required": True},
            {"name": "SQL", "weight": 1.0, "required": True},
            {"name": "Docker", "weight": 0.9, "required": False},
            {"name": "Problem Solving", "weight": 0.8, "required": False},
        ],
        "is_demo": True,
    },
    {
        "title": "Frontend Engineer (React & Next.js)",
        "company": "Benchmark Role (Demo)",
        "category": "Frontend",
        "experience_level": "Entry Level / New Grad",
        "location": "Remote",
        "description": (
            "Craft accessible, high-performance SaaS interfaces using Next.js, React, TypeScript, "
            "and Tailwind CSS while integrating seamlessly with RESTful backends."
        ),
        "required_skills": [
            {"name": "React", "weight": 1.8, "required": True},
            {"name": "Next.js", "weight": 1.6, "required": True},
            {"name": "TypeScript", "weight": 1.6, "required": True},
            {"name": "JavaScript", "weight": 1.4, "required": True},
            {"name": "Tailwind CSS", "weight": 1.4, "required": True},
            {"name": "HTML/CSS", "weight": 1.2, "required": True},
            {"name": "REST APIs", "weight": 1.1, "required": True},
            {"name": "Git & GitHub", "weight": 1.0, "required": True},
            {"name": "Automated Testing", "weight": 0.8, "required": False},
        ],
        "is_demo": True,
    },
    {
        "title": "Cloud & DevOps Engineer",
        "company": "Benchmark Role (Demo)",
        "category": "Cloud & DevOps",
        "experience_level": "Entry Level / 1+ Yrs",
        "location": "Hybrid",
        "description": (
            "Automate container deployments, CI/CD pipelines, and cloud infrastructure across AWS/GCP, "
            "Docker, Kubernetes, and Linux environments."
        ),
        "required_skills": [
            {"name": "Docker", "weight": 1.8, "required": True},
            {"name": "Linux", "weight": 1.6, "required": True},
            {"name": "Cloud (AWS/GCP/Azure)", "weight": 1.7, "required": True},
            {"name": "CI/CD", "weight": 1.5, "required": True},
            {"name": "Kubernetes", "weight": 1.4, "required": True},
            {"name": "Git & GitHub", "weight": 1.2, "required": True},
            {"name": "Python", "weight": 1.0, "required": False},
            {"name": "Communication", "weight": 0.8, "required": False},
        ],
        "is_demo": True,
    },
    {
        "title": "Software Development Engineer (SDE-1)",
        "company": "Benchmark Role (Demo)",
        "category": "Core Engineering",
        "experience_level": "New Grad",
        "location": "On-site / Hybrid",
        "description": (
            "Solve complex algorithmic and distributed systems challenges with strong CS fundamentals, "
            "DSA, System Design, SQL, and production Java or Python services."
        ),
        "required_skills": [
            {"name": "Data Structures & Algorithms", "weight": 1.9, "required": True},
            {"name": "System Design", "weight": 1.5, "required": True},
            {"name": "Python", "weight": 1.3, "required": True},
            {"name": "Java", "weight": 1.3, "required": False},
            {"name": "SQL", "weight": 1.2, "required": True},
            {"name": "REST APIs", "weight": 1.1, "required": True},
            {"name": "Git & GitHub", "weight": 1.0, "required": True},
            {"name": "Problem Solving", "weight": 1.0, "required": True},
        ],
        "is_demo": True,
    },
]


async def seed_initial_catalog(db: AsyncDatabase) -> None:
    """Seed canonical skills dictionary and clearly labeled demo benchmark jobs idempotently."""
    now = utc_now()
    for skill in SKILL_CATALOG:
        await db[Collections.SKILLS].update_one(
            {"name": skill["name"]},
            {
                "$set": {
                    "category": skill["category"],
                    "skill_type": skill["skill_type"],
                    "aliases": skill["aliases"],
                    "related": skill["related"],
                    "resources": skill["resources"],
                    "updated_at": now,
                },
                "$setOnInsert": {"created_at": now},
            },
            upsert=True,
        )

    for job in BENCHMARK_JOBS:
        await db[Collections.JOBS].update_one(
            {"title": job["title"], "is_demo": True},
            {
                "$set": {
                    "company": job["company"],
                    "category": job["category"],
                    "experience_level": job["experience_level"],
                    "location": job["location"],
                    "description": job["description"],
                    "required_skills": job["required_skills"],
                    "updated_at": now,
                },
                "$setOnInsert": {"created_at": now, "created_by": None, "is_demo": True},
            },
            upsert=True,
        )
