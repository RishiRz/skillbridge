from datetime import datetime, timezone
from typing import Any, Dict
from bson import ObjectId


class Collections:
    USERS = "users"
    RESUMES = "resumes"
    SKILLS = "skills"
    JOBS = "jobs"
    USER_SKILLS = "user_skills"
    JOB_MATCHES = "job_matches"
    ROADMAPS = "roadmaps"
    LEARNING_TASKS = "learning_tasks"
    INTERVIEWS = "interviews"


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def serialize_doc(doc: Dict[str, Any] | None) -> Dict[str, Any] | None:
    """Convert MongoDB document ObjectIds to strings for JSON serialization."""
    if doc is None:
        return None
    out: Dict[str, Any] = {}
    for key, value in doc.items():
        if key == "_id":
            out["id"] = str(value)
        elif isinstance(value, ObjectId):
            out[key] = str(value)
        elif isinstance(value, list):
            out[key] = [
                serialize_doc(item) if isinstance(item, dict)
                else (str(item) if isinstance(item, ObjectId) else item)
                for item in value
            ]
        elif isinstance(value, dict):
            out[key] = serialize_doc(value)
        else:
            out[key] = value
    return out
