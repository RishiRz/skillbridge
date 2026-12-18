from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class JobSkillRequirement(BaseModel):
    name: str = Field(..., min_length=1, max_length=80)
    weight: float = Field(default=1.0, ge=0.5, le=3.0)
    required: bool = True


class JobCreateRequest(BaseModel):
    title: str = Field(..., min_length=2, max_length=120)
    company: str = Field(default="Custom Role", max_length=120)
    category: str = Field(default="Software Engineering", max_length=80)
    experience_level: str = Field(default="Entry Level / New Grad", max_length=60)
    location: str = Field(default="Remote / Hybrid", max_length=80)
    description: str = Field(..., min_length=20, max_length=8000)
    required_skills: Optional[List[JobSkillRequirement]] = None


class JobResponse(BaseModel):
    id: str
    title: str
    company: str
    category: str
    experience_level: str
    location: str
    description: str
    required_skills: List[JobSkillRequirement]
    is_demo: bool = False
    created_at: datetime


class SkillMatchDetail(BaseModel):
    skill: str
    status: str  # "matched" | "semantic_match" | "missing"
    weight: float
    similarity: float
    required: bool


class JobMatchResponse(BaseModel):
    job_id: str
    job_title: str
    company: str
    category: str
    experience_level: str
    match_score: float
    base_score: float
    semantic_bonus: float
    matched_skills: List[str]
    semantic_matched_skills: List[str]
    missing_skills: List[str]
    explanation: str
    scoring_mode: str
    details: List[SkillMatchDetail]
    computed_at: datetime


class LearningResource(BaseModel):
    title: str
    provider: str
    url: str
    type: str


class SkillGapItem(BaseModel):
    skill: str
    category: str
    priority: str  # "High" | "Medium" | "Low"
    importance_weight: float
    current_level: int
    target_level: int
    resources: List[LearningResource]


class SkillGapCategoryMetric(BaseModel):
    category: str
    current_score: float
    required_score: float


class SkillGapAnalysisResponse(BaseModel):
    target_job_id: str
    target_job_title: str
    overall_readiness: float
    matched_count: int
    missing_count: int
    prioritized_gaps: List[SkillGapItem]
    category_metrics: List[SkillGapCategoryMetric]
    recommendations_summary: str
