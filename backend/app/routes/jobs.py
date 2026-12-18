from typing import List, Optional
from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.ai_engine.matching_engine import compute_job_match
from app.ai_engine.nlp_extractor import nlp_extractor
from app.database.mongodb import get_database
from app.models.collections import Collections, serialize_doc, utc_now
from app.schemas.jobs import JobCreateRequest, JobMatchResponse, JobResponse, JobSkillRequirement
from app.utils.security import get_current_user
from app.utils.validators import parse_object_id

router = APIRouter(prefix="/jobs", tags=["Jobs & Matching"])


def _to_job_response(doc: dict) -> JobResponse:
    return JobResponse(
        id=doc["id"],
        title=doc["title"],
        company=doc.get("company", "Custom Role"),
        category=doc.get("category", "Software Engineering"),
        experience_level=doc.get("experience_level", "Entry Level"),
        location=doc.get("location", "Remote"),
        description=doc["description"],
        required_skills=[JobSkillRequirement(**req) for req in doc.get("required_skills", [])],
        is_demo=bool(doc.get("is_demo", False)),
        created_at=doc["created_at"],
    )


@router.get("", response_model=List[JobResponse])
async def list_jobs(
    category: Optional[str] = Query(default=None),
    search: Optional[str] = Query(default=None),
    current_user=Depends(get_current_user),
    db=Depends(get_database),
):
    user_oid = ObjectId(current_user["id"])
    query: dict = {"$or": [{"is_demo": True}, {"created_by": user_oid}]}
    if category and category.lower() != "all":
        query["category"] = category
    if search:
        query["$and"] = [
            {
                "$or": [
                    {"title": {"$regex": search, "$options": "i"}},
                    {"description": {"$regex": search, "$options": "i"}},
                    {"company": {"$regex": search, "$options": "i"}},
                ]
            }
        ]
    docs = await db[Collections.JOBS].find(query).sort("created_at", -1).to_list(length=100)
    return [_to_job_response(serialize_doc(doc)) for doc in docs]  # type: ignore[arg-type]


@router.post("", response_model=JobResponse, status_code=status.HTTP_201_CREATED)
async def create_custom_job(
    payload: JobCreateRequest,
    current_user=Depends(get_current_user),
    db=Depends(get_database),
):
    req_skills = [s.model_dump() for s in payload.required_skills] if payload.required_skills else []
    if not req_skills:
        # Automatically extract required skills from pasted job description
        extracted, _ = nlp_extractor.extract_skills(f"{payload.title}\n{payload.description}")
        req_skills = [
            {
                "name": item["name"],
                "weight": 1.4 if item["skill_type"] == "technical" else 0.9,
                "required": True,
            }
            for item in extracted[:12]
        ]

    now = utc_now()
    job_doc = {
        "title": payload.title.strip(),
        "company": payload.company.strip(),
        "category": payload.category.strip(),
        "experience_level": payload.experience_level.strip(),
        "location": payload.location.strip(),
        "description": payload.description.strip(),
        "required_skills": req_skills,
        "is_demo": False,
        "created_by": ObjectId(current_user["id"]),
        "created_at": now,
        "updated_at": now,
    }
    res = await db[Collections.JOBS].insert_one(job_doc)
    job_doc["_id"] = res.inserted_id
    serialized = serialize_doc(job_doc)
    assert serialized is not None
    return _to_job_response(serialized)


@router.delete("/{job_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_custom_job(
    job_id: str,
    current_user=Depends(get_current_user),
    db=Depends(get_database),
):
    oid = parse_object_id(job_id, "job ID")
    res = await db[Collections.JOBS].delete_one(
        {"_id": oid, "created_by": ObjectId(current_user["id"]), "is_demo": False}
    )
    if res.deleted_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Custom job not found or benchmark roles cannot be deleted.",
        )
    return None


@router.post("/{job_id}/match", response_model=JobMatchResponse)
async def match_job(
    job_id: str,
    current_user=Depends(get_current_user),
    db=Depends(get_database),
):
    user_oid = ObjectId(current_user["id"])
    job_oid = parse_object_id(job_id, "job ID")
    job_doc = await db[Collections.JOBS].find_one(
        {"_id": job_oid, "$or": [{"is_demo": True}, {"created_by": user_oid}]}
    )
    if not job_doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job role not found.")

    user_skills = await db[Collections.USER_SKILLS].find({"user_id": user_oid}).to_list(length=200)
    skill_names = [s["skill_name"] for s in user_skills]
    result = compute_job_match(skill_names, job_doc)
    now = utc_now()

    await db[Collections.JOB_MATCHES].update_one(
        {"user_id": user_oid, "job_id": job_oid},
        {
            "$set": {
                "job_title": job_doc["title"],
                "match_score": result["match_score"],
                "base_score": result["base_score"],
                "semantic_bonus": result["semantic_bonus"],
                "matched_skills": result["matched_skills"],
                "semantic_matched_skills": result["semantic_matched_skills"],
                "missing_skills": result["missing_skills"],
                "explanation": result["explanation"],
                "scoring_mode": result["scoring_mode"],
                "computed_at": now,
            },
            "$setOnInsert": {"created_at": now, "user_id": user_oid, "job_id": job_oid},
        },
        upsert=True,
    )

    return JobMatchResponse(
        job_id=str(job_doc["_id"]),
        job_title=job_doc["title"],
        company=job_doc.get("company", ""),
        category=job_doc.get("category", ""),
        experience_level=job_doc.get("experience_level", ""),
        computed_at=now,
        **result,
    )


@router.get("/matches/all", response_model=List[JobMatchResponse])
async def match_all_jobs(
    sort_by: str = Query(default="score_desc", pattern="^(score_desc|score_asc|title)$"),
    current_user=Depends(get_current_user),
    db=Depends(get_database),
):
    user_oid = ObjectId(current_user["id"])
    jobs = await db[Collections.JOBS].find(
        {"$or": [{"is_demo": True}, {"created_by": user_oid}]}
    ).to_list(length=100)
    user_skills = await db[Collections.USER_SKILLS].find({"user_id": user_oid}).to_list(length=200)
    skill_names = [s["skill_name"] for s in user_skills]
    now = utc_now()

    responses: List[JobMatchResponse] = []
    for job_doc in jobs:
        result = compute_job_match(skill_names, job_doc)
        await db[Collections.JOB_MATCHES].update_one(
            {"user_id": user_oid, "job_id": job_doc["_id"]},
            {
                "$set": {
                    "job_title": job_doc["title"],
                    "match_score": result["match_score"],
                    "base_score": result["base_score"],
                    "semantic_bonus": result["semantic_bonus"],
                    "matched_skills": result["matched_skills"],
                    "semantic_matched_skills": result["semantic_matched_skills"],
                    "missing_skills": result["missing_skills"],
                    "explanation": result["explanation"],
                    "scoring_mode": result["scoring_mode"],
                    "computed_at": now,
                },
                "$setOnInsert": {"created_at": now, "user_id": user_oid, "job_id": job_doc["_id"]},
            },
            upsert=True,
        )
        responses.append(
            JobMatchResponse(
                job_id=str(job_doc["_id"]),
                job_title=job_doc["title"],
                company=job_doc.get("company", ""),
                category=job_doc.get("category", ""),
                experience_level=job_doc.get("experience_level", ""),
                computed_at=now,
                **result,
            )
        )

    if sort_by == "score_desc":
        responses.sort(key=lambda r: (-r.match_score, r.job_title))
    elif sort_by == "score_asc":
        responses.sort(key=lambda r: (r.match_score, r.job_title))
    else:
        responses.sort(key=lambda r: r.job_title)

    return responses
