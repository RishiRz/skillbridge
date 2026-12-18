import io
import re
from copy import deepcopy
from typing import Any, Dict, List
import pymupdf
from bson import ObjectId
from fastapi.testclient import TestClient

from app.database.mongodb import get_database
from app.main import app
from app.services.seed_service import seed_initial_catalog


class InMemoryCursor:
    def __init__(self, items: List[Dict[str, Any]]):
        self._items = items

    def sort(self, field: str, direction: int = 1):
        self._items.sort(
            key=lambda doc: (doc.get(field) is None, doc.get(field)),
            reverse=(direction < 0),
        )
        return self

    async def to_list(self, length: int = 100):
        return [deepcopy(x) for x in self._items[:length]]


def _match_filter(doc: Dict[str, Any], flt: Dict[str, Any]) -> bool:
    for key, val in flt.items():
        if key == "$or":
            if not any(_match_filter(doc, sub) for sub in val):
                return False
        elif key == "$and":
            if not all(_match_filter(doc, sub) for sub in val):
                return False
        elif isinstance(val, dict) and "$regex" in val:
            flags = re.IGNORECASE if "i" in val.get("$options", "") else 0
            if not re.search(val["$regex"], str(doc.get(key, "")), flags):
                return False
        else:
            if doc.get(key) != val:
                return False
    return True


class InMemoryCollection:
    def __init__(self):
        self.docs: List[Dict[str, Any]] = []

    async def create_index(self, *args, **kwargs):
        return None

    async def find_one(self, flt: Dict[str, Any]):
        for d in self.docs:
            if _match_filter(d, flt):
                return deepcopy(d)
        return None

    def find(self, flt: Dict[str, Any] | None = None):
        flt = flt or {}
        matched = [deepcopy(d) for d in self.docs if _match_filter(d, flt)]
        return InMemoryCursor(matched)

    async def insert_one(self, doc: Dict[str, Any]):
        item = deepcopy(doc)
        item.setdefault("_id", ObjectId())
        self.docs.append(item)

        class Res:
            inserted_id = item["_id"]
        return Res()

    async def insert_many(self, docs: List[Dict[str, Any]]):
        for d in docs:
            await self.insert_one(d)

    async def update_one(self, flt: Dict[str, Any], update: Dict[str, Any], upsert: bool = False):
        for idx, d in enumerate(self.docs):
            if _match_filter(d, flt):
                if "$set" in update:
                    d.update(deepcopy(update["$set"]))
                self.docs[idx] = d
                return
        if upsert:
            new_doc = deepcopy(flt)
            if "$setOnInsert" in update:
                new_doc.update(deepcopy(update["$setOnInsert"]))
            if "$set" in update:
                new_doc.update(deepcopy(update["$set"]))
            new_doc.setdefault("_id", ObjectId())
            self.docs.append(new_doc)

    async def find_one_and_update(self, flt: Dict[str, Any], update: Dict[str, Any], return_document: bool = True):
        for idx, d in enumerate(self.docs):
            if _match_filter(d, flt):
                if "$set" in update:
                    d.update(deepcopy(update["$set"]))
                self.docs[idx] = d
                return deepcopy(d)
        return None

    async def delete_one(self, flt: Dict[str, Any]):
        for idx, d in enumerate(self.docs):
            if _match_filter(d, flt):
                self.docs.pop(idx)
                class Res:
                    deleted_count = 1
                return Res()
        class Res:
            deleted_count = 0
        return Res()

    async def delete_many(self, flt: Dict[str, Any]):
        before = len(self.docs)
        self.docs = [d for d in self.docs if not _match_filter(d, flt)]
        class Res:
            deleted_count = before - len(self.docs)
        return Res()


class InMemoryDB:
    def __init__(self):
        self.collections: Dict[str, InMemoryCollection] = {}

    def __getitem__(self, name: str) -> InMemoryCollection:
        if name not in self.collections:
            self.collections[name] = InMemoryCollection()
        return self.collections[name]


def test_full_api_flow():
    import asyncio
    fake_db = InMemoryDB()
    asyncio.run(seed_initial_catalog(fake_db))  # type: ignore[arg-type]

    async def override_db():
        return fake_db

    app.dependency_overrides[get_database] = override_db
    client = TestClient(app)

    # 1. Register user
    reg = client.post(
        "/api/auth/register",
        json={
            "full_name": "Aarav Sharma",
            "email": "aarav@skillbridge.edu",
            "password": "StrongPassword123!",
            "target_role": "Full-Stack Software Engineer",
        },
    )
    assert reg.status_code == 201, reg.text
    token = reg.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 2. Protected route rejects unauthenticated access
    assert client.get("/api/profile").status_code == 401

    # 3. Dashboard for new user shows zero fabricated stats
    dash_new = client.get("/api/analytics/dashboard", headers=headers)
    assert dash_new.status_code == 200
    assert dash_new.json()["is_new_user"] is True
    assert dash_new.json()["stats"]["total_skills"] == 0

    # 4. Upload generated PDF resume
    pdf = pymupdf.open()
    page = pdf.new_page()
    page.insert_text(
        (72, 72),
        "Summary\nFinal year CSE student.\nEducation\nB.Tech CSE 2026\nSkills\nPython, TypeScript, React, FastAPI, MongoDB, Git\nProjects\nBuilt SkillBridge platform",
    )
    pdf_bytes = pdf.tobytes()
    pdf.close()

    upload = client.post(
        "/api/resumes/upload",
        headers=headers,
        files={"file": ("resume.pdf", io.BytesIO(pdf_bytes), "application/pdf")},
    )
    assert upload.status_code == 201, upload.text
    resume_id = upload.json()["id"]
    assert "Python" in upload.json()["technical_skills"]

    # 5. List jobs & compute match + skill gap + roadmap
    jobs_res = client.get("/api/jobs", headers=headers)
    assert jobs_res.status_code == 200
    first_job_id = jobs_res.json()[0]["id"]

    match_res = client.post(f"/api/jobs/{first_job_id}/match", headers=headers)
    assert match_res.status_code == 200
    assert match_res.json()["match_score"] > 0

    gap_res = client.get(f"/api/skill-gap/{first_job_id}", headers=headers)
    assert gap_res.status_code == 200

    roadmap_res = client.post(
        "/api/roadmaps/generate",
        headers=headers,
        json={"target_job_id": first_job_id, "weekly_hours": 8, "duration_weeks": 4},
    )
    assert roadmap_res.status_code == 201
    task_id = roadmap_res.json()["tasks"][0]["id"]

    toggle_res = client.patch(
        f"/api/roadmaps/tasks/{task_id}",
        headers=headers,
        json={"completed": True},
    )
    assert toggle_res.status_code == 200
    assert toggle_res.json()["completed"] is True

    # 6. Mock interview generate + submit
    gen_q = client.post(
        "/api/interviews/generate",
        headers=headers,
        json={"role": "Full-Stack Software Engineer", "difficulty": "Intermediate", "question_count": 2},
    )
    assert gen_q.status_code == 200
    questions = gen_q.json()

    sub_iv = client.post(
        "/api/interviews/submit",
        headers=headers,
        json={
            "role": "Full-Stack Software Engineer",
            "difficulty": "Intermediate",
            "questions": questions,
            "answers": [
                {"question_id": q["question_id"], "answer": "JWT uses stateless tokens with bcrypt password hashing and expiration checks because security matters."}
                for q in questions
            ],
        },
    )
    assert sub_iv.status_code == 201
    assert sub_iv.json()["overall_score"] > 0

    # 7. Reject unsupported file extensions
    bad_upload = client.post(
        "/api/resumes/upload",
        headers=headers,
        files={"file": ("malware.exe", io.BytesIO(b"MZ123"), "application/octet-stream")},
    )
    assert bad_upload.status_code == 400

    # 8. Custom job creation & automatic skill extraction
    custom_job = client.post(
        "/api/jobs",
        headers=headers,
        json={
            "title": "Junior FastAPI Developer",
            "company": "SkillBridge Labs",
            "category": "Backend",
            "experience_level": "New Grad",
            "location": "Remote",
            "description": "Build REST APIs in Python and FastAPI with MongoDB, Docker, and Automated Testing.",
        },
    )
    assert custom_job.status_code == 201
    custom_job_id = custom_job.json()["id"]

    # 9. Cross-user authorization check: User B cannot read or delete User A's resume or custom job
    reg_b = client.post(
        "/api/auth/register",
        json={
            "full_name": "Priya Verma",
            "email": "priya@skillbridge.edu",
            "password": "AnotherStrongPassword123!",
        },
    )
    assert reg_b.status_code == 201
    headers_b = {"Authorization": f"Bearer {reg_b.json()['access_token']}"}
    assert client.get(f"/api/resumes/{resume_id}", headers=headers_b).status_code == 404
    assert client.delete(f"/api/resumes/{resume_id}", headers=headers_b).status_code == 404
    assert client.delete(f"/api/jobs/{custom_job_id}", headers=headers_b).status_code == 404

    # 10. Owner can delete own resume and custom job
    assert client.delete(f"/api/resumes/{resume_id}", headers=headers).status_code == 204
    assert client.delete(f"/api/jobs/{custom_job_id}", headers=headers).status_code == 204

    # 11. Security headers & Cache-Control on auth
    assert reg.headers.get("x-content-type-options") == "nosniff"
    assert reg.headers.get("x-frame-options") == "DENY"
    assert reg.headers.get("cache-control") == "no-store"

    app.dependency_overrides.clear()


def test_production_config_and_rate_limiter():
    import pytest
    from app.config import Settings
    from app.utils.rate_limit import SlidingWindowRateLimiter
    from fastapi import HTTPException

    with pytest.raises(ValueError):
        Settings(ENVIRONMENT="production", JWT_SECRET_KEY="short")

    prod = Settings(
        ENVIRONMENT="production",
        JWT_SECRET_KEY="a-very-strong-production-secret-key-over-32-chars",
        CORS_ORIGINS="https://skillbridge.vercel.app/, 'http://localhost:3000/'",
    )
    assert prod.is_production is True
    assert prod.cors_origin_list == ["https://skillbridge.vercel.app", "http://localhost:3000"]

    client = TestClient(app)
    preflight = client.options(
        "/api/auth/login",
        headers={
            "Origin": "https://skillbridge-omega-plum.vercel.app",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type",
        },
    )
    assert preflight.status_code == 200
    assert preflight.headers.get("access-control-allow-origin") == "https://skillbridge-omega-plum.vercel.app"

    limiter = SlidingWindowRateLimiter()
    limiter.check("1.2.3.4:/api/auth/login", limit=2)
    limiter.check("1.2.3.4:/api/auth/login", limit=2)
    with pytest.raises(HTTPException) as exc:
        limiter.check("1.2.3.4:/api/auth/login", limit=2)
    assert exc.value.status_code == 429
