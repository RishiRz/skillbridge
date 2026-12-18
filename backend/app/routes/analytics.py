from typing import Any, Dict, List
from bson import ObjectId
from fastapi import APIRouter, Depends

from app.ai_engine.matching_engine import compute_job_match
from app.ai_engine.nlp_extractor import nlp_extractor
from app.database.mongodb import get_database
from app.models.collections import Collections
from app.utils.security import get_current_user

router = APIRouter(prefix="/analytics", tags=["Dashboard & Progress Analytics"])


@router.get("/dashboard")
async def get_dashboard_overview(
    current_user=Depends(get_current_user),
    db=Depends(get_database),
) -> Dict[str, Any]:
    user_oid = ObjectId(current_user["id"])

    resumes = await db[Collections.RESUMES].find({"user_id": user_oid}).sort("created_at", -1).to_list(length=20)
    user_skills = await db[Collections.USER_SKILLS].find({"user_id": user_oid}).to_list(length=200)
    tasks = await db[Collections.LEARNING_TASKS].find({"user_id": user_oid}).to_list(length=200)
    interviews = await db[Collections.INTERVIEWS].find({"user_id": user_oid}).sort("created_at", -1).to_list(length=20)
    jobs = await db[Collections.JOBS].find(
        {"$or": [{"is_demo": True}, {"created_by": user_oid}]}
    ).to_list(length=50)

    skill_names = [s["skill_name"] for s in user_skills]
    is_new_user = len(resumes) == 0 and len(user_skills) == 0 and len(tasks) == 0

    job_scores = []
    missing_counter: Dict[str, int] = {}
    for job in jobs:
        match = compute_job_match(skill_names, job)
        job_scores.append({
            "job_id": str(job["_id"]),
            "title": job["title"],
            "category": job.get("category", "General"),
            "match_score": match["match_score"],
            "matched_count": len(match["matched_skills"]),
            "missing_count": len(match["missing_skills"]),
            "is_demo": bool(job.get("is_demo", False)),
        })
        for m in match["missing_skills"]:
            missing_counter[m] = missing_counter.get(m, 0) + 1

    job_scores.sort(key=lambda j: -j["match_score"])
    avg_match_score = round(
        sum(j["match_score"] for j in job_scores) / len(job_scores), 1
    ) if (job_scores and skill_names) else 0.0

    completed_tasks = sum(1 for t in tasks if t.get("completed"))
    total_tasks = len(tasks)
    learning_progress = round((completed_tasks / total_tasks) * 100.0, 1) if total_tasks > 0 else 0.0

    top_missing = [
        {"skill": skill, "demand_count": count}
        for skill, count in sorted(missing_counter.items(), key=lambda x: (-x[1], x[0]))[:8]
    ]

    latest_resume = None
    if resumes:
        r = resumes[0]
        latest_resume = {
            "id": str(r["_id"]),
            "filename": r["filename"],
            "summary": r["summary"],
            "technical_count": len(r.get("technical_skills", [])),
            "soft_count": len(r.get("soft_skills", [])),
            "created_at": r["created_at"],
        }

    recent_activity: List[Dict[str, Any]] = []
    for r in resumes[:3]:
        recent_activity.append({
            "type": "resume",
            "title": f"Analyzed resume {r['filename']}",
            "meta": f"{len(r.get('extracted_skills', []))} skills extracted",
            "timestamp": r["created_at"],
        })
    for iv in interviews[:3]:
        recent_activity.append({
            "type": "interview",
            "title": f"Mock interview: {iv['role']}",
            "meta": f"Score: {iv['overall_score']}%",
            "timestamp": iv["created_at"],
        })
    for t in [t for t in tasks if t.get("completed") and t.get("completed_at")][:4]:
        recent_activity.append({
            "type": "task",
            "title": f"Completed: {t['title']}",
            "meta": t["skill"],
            "timestamp": t["completed_at"],
        })
    recent_activity.sort(key=lambda item: item["timestamp"], reverse=True)

    category_distribution: Dict[str, int] = {}
    for sk in user_skills:
        cat = sk.get("category", "General")
        category_distribution[cat] = category_distribution.get(cat, 0) + 1

    return {
        "is_new_user": is_new_user,
        "stats": {
            "total_skills": len(user_skills),
            "technical_skills": sum(1 for s in user_skills if s.get("skill_type") == "technical"),
            "soft_skills": sum(1 for s in user_skills if s.get("skill_type") == "soft"),
            "resumes_analyzed": len(resumes),
            "average_job_match": avg_match_score,
            "learning_progress": learning_progress,
            "completed_tasks": completed_tasks,
            "total_tasks": total_tasks,
            "interviews_completed": len(interviews),
        },
        "latest_resume": latest_resume,
        "recommended_roles": job_scores[:4],
        "top_missing_skills": top_missing,
        "skill_categories": [
            {"category": k, "count": v} for k, v in sorted(category_distribution.items())
        ],
        "recent_activity": recent_activity[:6],
        "ai_capabilities": nlp_extractor.get_capabilities(),
    }


@router.get("/progress")
async def get_progress_analytics(
    current_user=Depends(get_current_user),
    db=Depends(get_database),
) -> Dict[str, Any]:
    user_oid = ObjectId(current_user["id"])
    user_skills = await db[Collections.USER_SKILLS].find({"user_id": user_oid}).to_list(length=200)
    resumes = await db[Collections.RESUMES].find({"user_id": user_oid}).sort("created_at", 1).to_list(length=20)
    tasks = await db[Collections.LEARNING_TASKS].find({"user_id": user_oid}).sort("order", 1).to_list(length=200)
    interviews = await db[Collections.INTERVIEWS].find({"user_id": user_oid}).sort("created_at", 1).to_list(length=30)

    proficiency_by_category: Dict[str, List[int]] = {}
    for sk in user_skills:
        proficiency_by_category.setdefault(sk.get("category", "General"), []).append(int(sk.get("proficiency", 3)))

    category_progress = [
        {
            "category": cat,
            "skills_count": len(vals),
            "avg_proficiency": round(sum(vals) / len(vals), 2),
        }
        for cat, vals in sorted(proficiency_by_category.items())
    ]

    resume_history = [
        {
            "id": str(r["_id"]),
            "filename": r["filename"],
            "skill_count": len(r.get("extracted_skills", [])),
            "word_count": r.get("word_count", 0),
            "created_at": r["created_at"],
        }
        for r in resumes
    ]

    interview_trend = [
        {
            "id": str(iv["_id"]),
            "role": iv["role"],
            "difficulty": iv["difficulty"],
            "score": iv["overall_score"],
            "created_at": iv["created_at"],
        }
        for iv in interviews
    ]

    completed_tasks = [
        {
            "id": str(t["_id"]),
            "title": t["title"],
            "skill": t["skill"],
            "phase": t["phase"],
            "completed_at": t.get("completed_at"),
        }
        for t in tasks if t.get("completed")
    ]

    return {
        "total_skills": len(user_skills),
        "total_tasks": len(tasks),
        "completed_tasks_count": len(completed_tasks),
        "category_progress": category_progress,
        "resume_history": resume_history,
        "interview_trend": interview_trend,
        "completed_tasks": completed_tasks,
    }
