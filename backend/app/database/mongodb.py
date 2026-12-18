from typing import Optional
import certifi
from pymongo import ASCENDING, DESCENDING, AsyncMongoClient
from pymongo.asynchronous.database import AsyncDatabase
from fastapi import HTTPException, status

from app.config import get_settings
from app.models.collections import Collections


class MongoManager:
    """Manages the asynchronous PyMongo client and database handle."""

    client: Optional[AsyncMongoClient] = None
    db: Optional[AsyncDatabase] = None
    connected: bool = False
    last_error: Optional[str] = None


mongo_manager = MongoManager()


async def connect_to_mongo() -> None:
    """Initialize PyMongo AsyncMongoClient and verify connection."""
    settings = get_settings()
    try:
        uri = settings.MONGODB_URI
        client_kwargs = {"serverSelectionTimeoutMS": 5000}
        if uri.startswith("mongodb+srv://") or "ssl=true" in uri.lower() or "tls=true" in uri.lower():
            client_kwargs["tlsCAFile"] = certifi.where()
        client = AsyncMongoClient(uri, **client_kwargs)
        await client.admin.command("ping")
        mongo_manager.client = client
        mongo_manager.db = client[settings.MONGODB_DB_NAME]
        mongo_manager.connected = True
        mongo_manager.last_error = None
        await ensure_indexes(mongo_manager.db)
    except Exception as exc:
        mongo_manager.connected = False
        mongo_manager.last_error = str(exc)


async def close_mongo_connection() -> None:
    """Close PyMongo async client cleanly."""
    if mongo_manager.client is not None:
        await mongo_manager.client.close()
        mongo_manager.client = None
        mongo_manager.db = None
        mongo_manager.connected = False


async def ensure_indexes(db: AsyncDatabase) -> None:
    """Create unique and query performance indexes across all SkillBridge collections."""
    await db[Collections.USERS].create_index([("email", ASCENDING)], unique=True)
    await db[Collections.RESUMES].create_index([("user_id", ASCENDING), ("created_at", DESCENDING)])
    await db[Collections.SKILLS].create_index([("name", ASCENDING)], unique=True)
    await db[Collections.SKILLS].create_index([("category", ASCENDING)])
    await db[Collections.JOBS].create_index([("title", ASCENDING)])
    await db[Collections.JOBS].create_index([("category", ASCENDING), ("is_demo", ASCENDING)])
    await db[Collections.USER_SKILLS].create_index(
        [("user_id", ASCENDING), ("skill_name", ASCENDING)],
        unique=True,
    )
    await db[Collections.JOB_MATCHES].create_index(
        [("user_id", ASCENDING), ("job_id", ASCENDING)],
        unique=True,
    )
    await db[Collections.JOB_MATCHES].create_index([("user_id", ASCENDING), ("match_score", DESCENDING)])
    await db[Collections.ROADMAPS].create_index([("user_id", ASCENDING), ("created_at", DESCENDING)])
    await db[Collections.LEARNING_TASKS].create_index([("roadmap_id", ASCENDING), ("order", ASCENDING)])
    await db[Collections.LEARNING_TASKS].create_index([("user_id", ASCENDING), ("completed", ASCENDING)])
    await db[Collections.INTERVIEWS].create_index([("user_id", ASCENDING), ("created_at", DESCENDING)])


async def get_database() -> AsyncDatabase:
    """FastAPI dependency providing the active MongoDB database instance."""
    if mongo_manager.db is None or not mongo_manager.connected:
        await connect_to_mongo()
    if mongo_manager.db is None or not mongo_manager.connected:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database connection unavailable. Please check MONGODB_URI configuration.",
        )
    return mongo_manager.db
