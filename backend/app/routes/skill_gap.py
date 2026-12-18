from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException, status

from app.ai_engine.matching_engine import build_skill_gap_analysis
from app.database.mongodb import get_database
from app.models.collections import Collections
from app.schemas.jobs import SkillGapAnalysisResponse
from app.utils.security import get_current_user
from app.utils.validators import parse_object_id

router = APIRouter(prefix="/skill-gap", tags=["Skill Gap Analysis"])


@router.get("/{job_id}", response_model=SkillGapAnalysisResponse)
async def analyze_skill_gap(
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
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Target job role not found.")

    user_skills = await db[Collections.USER_SKILLS].find({"user_id": user_oid}).to_list(length=200)
    analysis = build_skill_gap_analysis(user_skills, job_doc)
    return SkillGapAnalysisResponse(**analysis)
