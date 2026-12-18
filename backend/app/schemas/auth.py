from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, EmailStr, Field


class UserRegisterRequest(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)
    target_role: Optional[str] = Field(default="Full-Stack Software Engineer", max_length=120)
    university: Optional[str] = Field(default="", max_length=140)
    graduation_year: Optional[int] = Field(default=2026, ge=2020, le=2035)


class UserLoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1, max_length=128)


class UserProfileResponse(BaseModel):
    id: str
    full_name: str
    email: EmailStr
    target_role: str
    university: str = ""
    graduation_year: Optional[int] = None
    bio: str = ""
    github_url: str = ""
    linkedin_url: str = ""
    preferred_skills: List[str] = []
    created_at: datetime
    updated_at: datetime


class AuthTokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserProfileResponse


class ProfileUpdateRequest(BaseModel):
    full_name: Optional[str] = Field(default=None, min_length=2, max_length=100)
    target_role: Optional[str] = Field(default=None, max_length=120)
    university: Optional[str] = Field(default=None, max_length=140)
    graduation_year: Optional[int] = Field(default=None, ge=2020, le=2035)
    bio: Optional[str] = Field(default=None, max_length=600)
    github_url: Optional[str] = Field(default=None, max_length=200)
    linkedin_url: Optional[str] = Field(default=None, max_length=200)
    preferred_skills: Optional[List[str]] = None
