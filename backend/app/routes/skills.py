from typing import List
from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException, status

from app.ai_engine.skill_catalog import canonicalize_skill
from app.database.mongodb import get_database
from app.models.collections import Collections, serialize_doc, utc_now
from app.schemas.resume import UserSkillCreate, UserSkillResponse
from app.utils.security import get_current_user
from app.utils.validators import parse_object_id

router = APIRouter(prefix="/skills", tags=["Skills"])


@router.get("/catalog")
async def get_skill_catalog(db=Depends(get_database)):
    cursor = db[Collections.SKILLS].find({}).sort("name", 1)
    docs = await cursor.to_list(length=200)
    return [serialize_doc(doc) for doc in docs]


@router.get("/my", response_model=List[UserSkillResponse])
async def get_my_skills(current_user=Depends(get_current_user), db=Depends(get_database)):
    cursor = db[Collections.USER_SKILLS].find({"user_id": ObjectId(current_user["id"])}).sort("skill_name", 1)
    docs = await cursor.to_list(length=200)
    out = []
    for doc in docs:
        s = serialize_doc(doc)
        assert s is not None
        out.append(
            UserSkillResponse(
                id=s["id"],
                skill_name=s["skill_name"],
                category=s["category"],
                skill_type=s["skill_type"],
                proficiency=s["proficiency"],
                source=s.get("source", "manual"),
                updated_at=s["updated_at"],
            )
        )
    return out


@router.post("/my", response_model=UserSkillResponse, status_code=status.HTTP_201_CREATED)
async def upsert_my_skill(
    payload: UserSkillCreate,
    current_user=Depends(get_current_user),
    db=Depends(get_database),
):
    canonical = canonicalize_skill(payload.skill_name)
    skill_name = canonical["name"] if canonical else payload.skill_name.strip()
    category = canonical["category"] if canonical else (payload.category or "General")
    skill_type = canonical["skill_type"] if canonical else payload.skill_type

    now = utc_now()
    user_oid = ObjectId(current_user["id"])
    await db[Collections.USER_SKILLS].update_one(
        {"user_id": user_oid, "skill_name": skill_name},
        {
            "$set": {
                "category": category,
                "skill_type": skill_type,
                "proficiency": payload.proficiency,
                "source": "manual",
                "updated_at": now,
            },
            "$setOnInsert": {"created_at": now, "user_id": user_oid, "skill_name": skill_name},
        },
        upsert=True,
    )
    doc = await db[Collections.USER_SKILLS].find_one({"user_id": user_oid, "skill_name": skill_name})
    s = serialize_doc(doc)
    assert s is not None
    return UserSkillResponse(
        id=s["id"],
        skill_name=s["skill_name"],
        category=s["category"],
        skill_type=s["skill_type"],
        proficiency=s["proficiency"],
        source=s.get("source", "manual"),
        updated_at=s["updated_at"],
    )


@router.delete("/my/{skill_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_my_skill(
    skill_id: str,
    current_user=Depends(get_current_user),
    db=Depends(get_database),
):
    oid = parse_object_id(skill_id, "skill ID")
    res = await db[Collections.USER_SKILLS].delete_one(
        {"_id": oid, "user_id": ObjectId(current_user["id"])}
    )
    if res.deleted_count == 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Skill entry not found.")
    return None
