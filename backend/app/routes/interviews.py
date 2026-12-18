from typing import List
from bson import ObjectId
from fastapi import APIRouter, Depends, status

from app.ai_engine.interview_engine import evaluate_interview_answers, generate_interview_questions
from app.database.mongodb import get_database
from app.models.collections import Collections, serialize_doc, utc_now
from app.schemas.roadmap_interview import (
    InterviewGenerateRequest,
    InterviewQuestionItem,
    InterviewSessionResponse,
    InterviewSubmitRequest,
)
from app.utils.security import get_current_user

router = APIRouter(prefix="/interviews", tags=["Mock Interviews"])


@router.post("/generate", response_model=List[InterviewQuestionItem])
async def generate_questions(
    payload: InterviewGenerateRequest,
    current_user=Depends(get_current_user),
):
    questions = generate_interview_questions(payload.role, payload.difficulty, payload.question_count)
    return [InterviewQuestionItem(**q) for q in questions]


@router.post("/submit", response_model=InterviewSessionResponse, status_code=status.HTTP_201_CREATED)
async def submit_interview(
    payload: InterviewSubmitRequest,
    current_user=Depends(get_current_user),
    db=Depends(get_database),
):
    questions_dicts = [q.model_dump() for q in payload.questions]
    answers_dicts = [a.model_dump() for a in payload.answers]
    evaluation = evaluate_interview_answers(questions_dicts, answers_dicts)

    now = utc_now()
    session_doc = {
        "user_id": ObjectId(current_user["id"]),
        "role": payload.role,
        "difficulty": payload.difficulty,
        "overall_score": evaluation["overall_score"],
        "evaluation_mode": evaluation["evaluation_mode"],
        "results": evaluation["results"],
        "summary_feedback": evaluation["summary_feedback"],
        "created_at": now,
    }
    res = await db[Collections.INTERVIEWS].insert_one(session_doc)
    session_doc["_id"] = res.inserted_id
    serialized = serialize_doc(session_doc)
    assert serialized is not None
    return InterviewSessionResponse(**serialized)


@router.get("/history", response_model=List[InterviewSessionResponse])
async def get_interview_history(
    current_user=Depends(get_current_user),
    db=Depends(get_database),
):
    docs = await db[Collections.INTERVIEWS].find(
        {"user_id": ObjectId(current_user["id"])}
    ).sort("created_at", -1).to_list(length=30)
    return [InterviewSessionResponse(**serialize_doc(doc)) for doc in docs]  # type: ignore[arg-type]
