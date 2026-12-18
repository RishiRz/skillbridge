from datetime import datetime
from typing import Dict, List, Optional
from pydantic import BaseModel, Field


class ExtractedSkillItem(BaseModel):
    name: str
    category: str
    skill_type: str  # "technical" | "soft"
    confidence: float = Field(ge=0.0, le=1.0)
    source: str  # "dictionary" | "spacy_nlp" | "semantic"


class ResumeAnalysisResponse(BaseModel):
    id: str
    filename: str
    file_type: str
    file_size_bytes: int
    word_count: int
    summary: str
    technical_skills: List[str]
    soft_skills: List[str]
    extracted_skills: List[ExtractedSkillItem]
    education: List[str]
    experience: List[str]
    projects: List[str]
    extraction_engine: Dict[str, bool | str]
    created_at: datetime


class UserSkillCreate(BaseModel):
    skill_name: str = Field(..., min_length=1, max_length=80)
    category: Optional[str] = Field(default="General", max_length=60)
    skill_type: str = Field(default="technical", pattern="^(technical|soft)$")
    proficiency: int = Field(default=3, ge=1, le=5)


class UserSkillResponse(BaseModel):
    id: str
    skill_name: str
    category: str
    skill_type: str
    proficiency: int
    source: str
    updated_at: datetime
