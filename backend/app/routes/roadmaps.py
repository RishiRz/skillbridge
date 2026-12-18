from typing import List
from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException, status

from app.ai_engine.matching_engine import build_skill_gap_analysis, generate_roadmap_tasks
from app.database.mongodb import get_database
from app.models.collections import Collections, serialize_doc, utc_now
from app.schemas.roadmap_interview import (
    LearningTaskResponse,
    RoadmapGenerateRequest,
    RoadmapResponse,
    TaskToggleRequest,
)
from app.utils.security import get_current_user
from app.utils.validators import parse_object_id

router = APIRouter(prefix="/roadmaps", tags=["Career Roadmaps"])


async def _hydrate_roadmap(db, roadmap_doc: dict) -> RoadmapResponse:
    roadmap_oid = roadmap_doc["_id"]
    tasks_raw = await db[Collections.LEARNING_TASKS].find({"roadmap_id": roadmap_oid}).sort("order", 1).to_list(length=100)
    tasks: List[LearningTaskResponse] = []
    completed_count = 0
    for task in tasks_raw:
        s = serialize_doc(task)
        assert s is not None
        if s.get("completed"):
            completed_count += 1
        tasks.append(LearningTaskResponse(**s))

    total = len(tasks)
    progress = round((completed_count / total) * 100.0, 1) if total > 0 else 0.0
    s_map = serialize_doc(roadmap_doc)
    assert s_map is not None
    return RoadmapResponse(
        id=s_map["id"],
        target_job_id=str(roadmap_doc["target_job_id"]),
        target_job_title=roadmap_doc["target_job_title"],
        weekly_hours=roadmap_doc["weekly_hours"],
        duration_weeks=roadmap_doc["duration_weeks"],
        total_tasks=total,
        completed_tasks=completed_count,
        progress_percent=progress,
        tasks=tasks,
        created_at=roadmap_doc["created_at"],
    )


@router.get("", response_model=List[RoadmapResponse])
async def list_roadmaps(current_user=Depends(get_current_user), db=Depends(get_database)):
    docs = await db[Collections.ROADMAPS].find({"user_id": ObjectId(current_user["id"])}).sort("created_at", -1).to_list(length=20)
    return [await _hydrate_roadmap(db, doc) for doc in docs]


@router.post("/generate", response_model=RoadmapResponse, status_code=status.HTTP_201_CREATED)
async def generate_roadmap(
    payload: RoadmapGenerateRequest,
    current_user=Depends(get_current_user),
    db=Depends(get_database),
):
    user_oid = ObjectId(current_user["id"])
    job_oid = parse_object_id(payload.target_job_id, "job ID")
    job_doc = await db[Collections.JOBS].find_one(
        {"_id": job_oid, "$or": [{"is_demo": True}, {"created_by": user_oid}]}
    )
    if not job_doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Target job role not found.")

    user_skills = await db[Collections.USER_SKILLS].find({"user_id": user_oid}).to_list(length=200)
    gap = build_skill_gap_analysis(user_skills, job_doc)
    generated_tasks = generate_roadmap_tasks(
        gap["prioritized_gaps"],
        weekly_hours=payload.weekly_hours,
        duration_weeks=payload.duration_weeks,
        target_job_title=job_doc["title"],
    )

    now = utc_now()
    roadmap_doc = {
        "user_id": user_oid,
        "target_job_id": job_oid,
        "target_job_title": job_doc["title"],
        "weekly_hours": payload.weekly_hours,
        "duration_weeks": payload.duration_weeks,
        "created_at": now,
    }
    res = await db[Collections.ROADMAPS].insert_one(roadmap_doc)
    roadmap_oid = res.inserted_id
    roadmap_doc["_id"] = roadmap_oid

    if generated_tasks:
        task_docs = []
        for task in generated_tasks:
            task_docs.append({
                **task,
                "roadmap_id": roadmap_oid,
                "user_id": user_oid,
                "created_at": now,
            })
        await db[Collections.LEARNING_TASKS].insert_many(task_docs)

    return await _hydrate_roadmap(db, roadmap_doc)


@router.patch("/tasks/{task_id}", response_model=LearningTaskResponse)
async def toggle_learning_task(
    task_id: str,
    payload: TaskToggleRequest,
    current_user=Depends(get_current_user),
    db=Depends(get_database),
):
    oid = parse_object_id(task_id, "task ID")
    user_oid = ObjectId(current_user["id"])
    now = utc_now()
    update_fields = {
        "completed": payload.completed,
        "completed_at": now if payload.completed else None,
    }
    res = await db[Collections.LEARNING_TASKS].find_one_and_update(
        {"_id": oid, "user_id": user_oid},
        {"$set": update_fields},
        return_document=True,
    )
    if not res:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Learning task not found.")
    s = serialize_doc(res)
    assert s is not None
    return LearningTaskResponse(**s)


@router.delete("/{roadmap_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_roadmap(
    roadmap_id: str,
    current_user=Depends(get_current_user),
    db=Depends(get_database),
):
    oid = parse_object_id(roadmap_id, "roadmap ID")
    user_oid = ObjectId(current_user["id"])
    res = await db[Collections.ROADMAPS].delete_one({"_id": oid, "user_id": user_oid})
    if res.deleted_count == 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Roadmap not found.")
    await db[Collections.LEARNING_TASKS].delete_many({"roadmap_id": oid, "user_id": user_oid})
    return None
