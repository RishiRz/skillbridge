from fastapi import APIRouter, Depends, HTTPException, status
from pymongo.errors import DuplicateKeyError

from app.database.mongodb import get_database
from app.models.collections import Collections, serialize_doc, utc_now
from app.schemas.auth import (
    AuthTokenResponse,
    UserLoginRequest,
    UserProfileResponse,
    UserRegisterRequest,
)
from app.utils.rate_limit import enforce_auth_rate_limit
from app.utils.security import (
    create_access_token,
    get_current_user,
    hash_password,
    verify_password,
)

router = APIRouter(prefix="/auth", tags=["Authentication"])


def _to_user_profile(doc: dict) -> UserProfileResponse:
    return UserProfileResponse(
        id=doc["id"],
        full_name=doc["full_name"],
        email=doc["email"],
        target_role=doc.get("target_role", "Full-Stack Software Engineer"),
        university=doc.get("university", ""),
        graduation_year=doc.get("graduation_year"),
        bio=doc.get("bio", ""),
        github_url=doc.get("github_url", ""),
        linkedin_url=doc.get("linkedin_url", ""),
        preferred_skills=doc.get("preferred_skills", []),
        created_at=doc["created_at"],
        updated_at=doc["updated_at"],
    )


@router.post(
    "/register",
    response_model=AuthTokenResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(enforce_auth_rate_limit)],
)
async def register_user(payload: UserRegisterRequest, db=Depends(get_database)):
    email = payload.email.lower().strip()
    existing = await db[Collections.USERS].find_one({"email": email})
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        )

    now = utc_now()
    user_doc = {
        "full_name": payload.full_name.strip(),
        "email": email,
        "password_hash": hash_password(payload.password),
        "target_role": (payload.target_role or "Full-Stack Software Engineer").strip(),
        "university": (payload.university or "").strip(),
        "graduation_year": payload.graduation_year,
        "bio": "",
        "github_url": "",
        "linkedin_url": "",
        "preferred_skills": [],
        "created_at": now,
        "updated_at": now,
    }

    try:
        result = await db[Collections.USERS].insert_one(user_doc)
    except DuplicateKeyError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        ) from exc

    user_doc["_id"] = result.inserted_id
    serialized = serialize_doc(user_doc)
    assert serialized is not None
    token = create_access_token(serialized["id"], serialized["email"])
    return AuthTokenResponse(access_token=token, user=_to_user_profile(serialized))


@router.post(
    "/login",
    response_model=AuthTokenResponse,
    dependencies=[Depends(enforce_auth_rate_limit)],
)
async def login_user(payload: UserLoginRequest, db=Depends(get_database)):
    email = payload.email.lower().strip()
    user_doc = await db[Collections.USERS].find_one({"email": email})
    if not user_doc or not verify_password(payload.password, user_doc.get("password_hash", "")):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )

    serialized = serialize_doc(user_doc)
    assert serialized is not None
    token = create_access_token(serialized["id"], serialized["email"])
    return AuthTokenResponse(access_token=token, user=_to_user_profile(serialized))


@router.get("/me", response_model=UserProfileResponse)
async def get_me(current_user=Depends(get_current_user)):
    return _to_user_profile(current_user)
