from bson import ObjectId
from fastapi import APIRouter, Depends

from app.database.mongodb import get_database
from app.models.collections import Collections, serialize_doc, utc_now
from app.schemas.auth import ProfileUpdateRequest, UserProfileResponse
from app.routes.auth import _to_user_profile
from app.utils.security import get_current_user

router = APIRouter(prefix="/profile", tags=["Profile"])


@router.get("", response_model=UserProfileResponse)
async def get_profile(current_user=Depends(get_current_user)):
    return _to_user_profile(current_user)


@router.put("", response_model=UserProfileResponse)
async def update_profile(
    payload: ProfileUpdateRequest,
    current_user=Depends(get_current_user),
    db=Depends(get_database),
):
    updates = {k: v for k, v in payload.model_dump(exclude_unset=True).items() if v is not None}
    if "preferred_skills" in updates:
        updates["preferred_skills"] = [s.strip() for s in updates["preferred_skills"] if s.strip()]
    updates["updated_at"] = utc_now()

    await db[Collections.USERS].update_one(
        {"_id": ObjectId(current_user["id"])},
        {"$set": updates},
    )
    updated_doc = await db[Collections.USERS].find_one({"_id": ObjectId(current_user["id"])})
    serialized = serialize_doc(updated_doc)
    assert serialized is not None
    serialized.pop("password_hash", None)
    return _to_user_profile(serialized)
