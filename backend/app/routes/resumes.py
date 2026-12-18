from typing import List
from bson import ObjectId
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status

from app.ai_engine.nlp_extractor import nlp_extractor
from app.ai_engine.resume_parser import extract_resume_text, parse_resume_sections
from app.config import get_settings
from app.database.mongodb import get_database
from app.models.collections import Collections, serialize_doc, utc_now
from app.schemas.resume import ResumeAnalysisResponse
from app.utils.security import get_current_user
from app.utils.validators import parse_object_id, validate_resume_file

router = APIRouter(prefix="/resumes", tags=["Resumes"])


def _to_resume_response(doc: dict) -> ResumeAnalysisResponse:
    return ResumeAnalysisResponse(
        id=doc["id"],
        filename=doc["filename"],
        file_type=doc["file_type"],
        file_size_bytes=doc["file_size_bytes"],
        word_count=doc["word_count"],
        summary=doc["summary"],
        technical_skills=doc["technical_skills"],
        soft_skills=doc["soft_skills"],
        extracted_skills=doc["extracted_skills"],
        education=doc["education"],
        experience=doc["experience"],
        projects=doc["projects"],
        extraction_engine=doc["extraction_engine"],
        created_at=doc["created_at"],
    )


@router.post("/upload", response_model=ResumeAnalysisResponse, status_code=status.HTTP_201_CREATED)
async def upload_and_analyze_resume(
    file: UploadFile = File(...),
    current_user=Depends(get_current_user),
    db=Depends(get_database),
):
    settings = get_settings()
    file_bytes = await file.read()
    ext = validate_resume_file(
        filename=file.filename,
        content_type=file.content_type,
        size_bytes=len(file_bytes),
        max_bytes=settings.max_upload_bytes,
    )

    try:
        raw_text = extract_resume_text(file_bytes, ext)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to parse {ext} file. Ensure the document is not corrupted or password-protected.",
        ) from exc

    if len(raw_text.strip()) < 20:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Could not extract readable text from this resume (scanned image PDFs require OCR).",
        )

    sections = parse_resume_sections(raw_text)
    extracted_skills, engine_meta = nlp_extractor.extract_skills(raw_text)
    technical_skills = [s["name"] for s in extracted_skills if s["skill_type"] == "technical"]
    soft_skills = [s["name"] for s in extracted_skills if s["skill_type"] == "soft"]

    now = utc_now()
    user_oid = ObjectId(current_user["id"])
    resume_doc = {
        "user_id": user_oid,
        "filename": file.filename,
        "file_type": ext.lstrip(".").upper(),
        "file_size_bytes": len(file_bytes),
        "word_count": sections["word_count"],
        "raw_text_preview": raw_text[:2500],
        "summary": sections["summary"],
        "technical_skills": technical_skills,
        "soft_skills": soft_skills,
        "extracted_skills": extracted_skills,
        "education": sections["education"],
        "experience": sections["experience"],
        "projects": sections["projects"],
        "extraction_engine": engine_meta,
        "created_at": now,
    }
    inserted = await db[Collections.RESUMES].insert_one(resume_doc)
    resume_doc["_id"] = inserted.inserted_id

    # Sync extracted skills into user_skills collection without overwriting higher manual proficiencies
    for skill in extracted_skills:
        proficiency = 4 if float(skill["confidence"]) >= 0.85 else 3
        await db[Collections.USER_SKILLS].update_one(
            {"user_id": user_oid, "skill_name": skill["name"]},
            {
                "$setOnInsert": {
                    "user_id": user_oid,
                    "skill_name": skill["name"],
                    "category": skill["category"],
                    "skill_type": skill["skill_type"],
                    "proficiency": proficiency,
                    "source": f"resume:{skill['source']}",
                    "created_at": now,
                },
                "$set": {"updated_at": now},
            },
            upsert=True,
        )

    serialized = serialize_doc(resume_doc)
    assert serialized is not None
    return _to_resume_response(serialized)


@router.get("", response_model=List[ResumeAnalysisResponse])
async def list_resumes(current_user=Depends(get_current_user), db=Depends(get_database)):
    cursor = db[Collections.RESUMES].find({"user_id": ObjectId(current_user["id"])}).sort("created_at", -1)
    docs = await cursor.to_list(length=50)
    return [_to_resume_response(serialize_doc(doc)) for doc in docs]  # type: ignore[arg-type]


@router.get("/{resume_id}", response_model=ResumeAnalysisResponse)
async def get_resume(
    resume_id: str,
    current_user=Depends(get_current_user),
    db=Depends(get_database),
):
    oid = parse_object_id(resume_id, "resume ID")
    doc = await db[Collections.RESUMES].find_one({"_id": oid, "user_id": ObjectId(current_user["id"])})
    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resume analysis not found.")
    serialized = serialize_doc(doc)
    assert serialized is not None
    return _to_resume_response(serialized)


@router.delete("/{resume_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_resume(
    resume_id: str,
    current_user=Depends(get_current_user),
    db=Depends(get_database),
):
    oid = parse_object_id(resume_id, "resume ID")
    result = await db[Collections.RESUMES].delete_one(
        {"_id": oid, "user_id": ObjectId(current_user["id"])}
    )
    if result.deleted_count == 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resume analysis not found.")
    return None
