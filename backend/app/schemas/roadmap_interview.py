from datetime import datetime
from typing import Dict, List, Optional
from pydantic import BaseModel, Field


class RoadmapGenerateRequest(BaseModel):
    target_job_id: str
    weekly_hours: int = Field(default=10, ge=2, le=50)
    duration_weeks: int = Field(default=6, ge=2, le=16)


class LearningTaskResponse(BaseModel):
    id: str
    roadmap_id: str
    phase: str
    week: int
    order: int
    skill: str
    title: str
    description: str
    estimated_hours: int
    priority: str
    completed: bool
    resource_title: str
    resource_url: str
    completed_at: Optional[datetime] = None


class RoadmapResponse(BaseModel):
    id: str
    target_job_id: str
    target_job_title: str
    weekly_hours: int
    duration_weeks: int
    total_tasks: int
    completed_tasks: int
    progress_percent: float
    tasks: List[LearningTaskResponse]
    created_at: datetime


class TaskToggleRequest(BaseModel):
    completed: bool


class InterviewGenerateRequest(BaseModel):
    role: str = Field(..., min_length=2, max_length=120)
    difficulty: str = Field(default="Intermediate", pattern="^(Beginner|Intermediate|Advanced)$")
    question_count: int = Field(default=3, ge=1, le=5)


class InterviewQuestionItem(BaseModel):
    question_id: str
    topic: str
    question: str
    expected_keywords: List[str]
    rubric_criteria: List[str]


class InterviewSubmissionItem(BaseModel):
    question_id: str
    answer: str = Field(..., min_length=5, max_length=4000)


class InterviewSubmitRequest(BaseModel):
    role: str
    difficulty: str
    questions: List[InterviewQuestionItem]
    answers: List[InterviewSubmissionItem]


class EvaluatedQuestionResult(BaseModel):
    question_id: str
    question: str
    topic: str
    answer: str
    rubric_score: float
    objective_metrics: Dict[str, object]
    ai_feedback: str
    matched_concepts: List[str]
    missing_concepts: List[str]


class InterviewSessionResponse(BaseModel):
    id: str
    role: str
    difficulty: str
    overall_score: float
    evaluation_mode: str
    results: List[EvaluatedQuestionResult]
    summary_feedback: str
    created_at: datetime
