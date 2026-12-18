import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.ai_engine.nlp_extractor import nlp_extractor
from app.config import get_settings
from app.database.mongodb import close_mongo_connection, connect_to_mongo, mongo_manager
from app.routes import (
    analytics,
    auth,
    interviews,
    jobs,
    profile,
    resumes,
    roadmaps,
    skill_gap,
    skills,
)
from app.services.seed_service import seed_initial_catalog

logger = logging.getLogger("skillbridge")


@asynccontextmanager
async def lifespan(app: FastAPI):
    await connect_to_mongo()
    if mongo_manager.connected and mongo_manager.db is not None:
        await seed_initial_catalog(mongo_manager.db)
    yield
    await close_mongo_connection()


settings = get_settings()
show_docs = settings.ENABLE_DOCS and not settings.is_production

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="SkillBridge – AI-Powered Career Guidance and Skill Gap Analysis Platform API",
    docs_url="/docs" if show_docs else None,
    redoc_url="/redoc" if show_docs else None,
    openapi_url="/openapi.json" if show_docs else None,
    lifespan=lifespan,
)

@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    if request.url.path.startswith("/api/auth"):
        response.headers["Cache-Control"] = "no-store"
    return response


# Register CORSMiddleware last so it wraps outermost and handles preflight + error responses
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins="https://skillbridge-omega-plum.vercel.app",
#     allow_origin_regex=settings.CORS_ORIGIN_REGEX or None,
#     allow_credentials=True,
#     allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
#     allow_headers=["Authorization", "Content-Type"],
# )
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://skillbridge-omega-plum.vercel.app",
    ],
    allow_origin_regex=r"^https://skillbridge-[a-zA-Z0-9-]+\.vercel\.app$",
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    logger.exception("Unhandled error on %s %s", request.method, request.url.path, exc_info=exc)
    return JSONResponse(
        status_code=500,
        content={"detail": "An internal server error occurred. Please try again later."},
    )


API_PREFIX = "/api"
app.include_router(auth.router, prefix=API_PREFIX)
app.include_router(profile.router, prefix=API_PREFIX)
app.include_router(resumes.router, prefix=API_PREFIX)
app.include_router(skills.router, prefix=API_PREFIX)
app.include_router(jobs.router, prefix=API_PREFIX)
app.include_router(skill_gap.router, prefix=API_PREFIX)
app.include_router(roadmaps.router, prefix=API_PREFIX)
app.include_router(interviews.router, prefix=API_PREFIX)
app.include_router(analytics.router, prefix=API_PREFIX)


@app.get("/api/health", tags=["Health"])
async def health_check():
    db_error = None
    if not mongo_manager.connected:
        db_error = "unavailable" if settings.is_production else mongo_manager.last_error
    return {
        "status": "ok" if mongo_manager.connected else "degraded",
        "environment": settings.ENVIRONMENT,
        "service": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "database": "connected" if mongo_manager.connected else "disconnected",
        "database_error": db_error,
        "ai_capabilities": nlp_extractor.get_capabilities(),
    }
