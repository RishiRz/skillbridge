import io
import pymupdf
from docx import Document

from app.ai_engine.interview_engine import evaluate_interview_answers, generate_interview_questions
from app.ai_engine.matching_engine import build_skill_gap_analysis, compute_job_match, generate_roadmap_tasks
from app.ai_engine.nlp_extractor import nlp_extractor
from app.ai_engine.resume_parser import extract_resume_text, parse_resume_sections


def test_pdf_and_docx_extraction():
    # Generate real PDF bytes in memory via PyMuPDF
    pdf = pymupdf.open()
    page = pdf.new_page()
    page.insert_text((72, 72), "Education\nB.Tech Computer Science\nSkills\nPython, React, FastAPI, MongoDB, Docker, Communication")
    pdf_bytes = pdf.tobytes()
    pdf.close()

    extracted_pdf = extract_resume_text(pdf_bytes, ".pdf")
    assert "Python" in extracted_pdf
    assert "FastAPI" in extracted_pdf

    # Generate real DOCX bytes in memory via python-docx
    docx_buf = io.BytesIO()
    doc = Document()
    doc.add_heading("Experience", level=1)
    doc.add_paragraph("Software Engineer Intern building Next.js and TypeScript dashboards.")
    doc.save(docx_buf)
    extracted_docx = extract_resume_text(docx_buf.getvalue(), ".docx")
    assert "TypeScript" in extracted_docx

    sections = parse_resume_sections(extracted_pdf)
    assert len(sections["education"]) >= 1


def test_skill_extraction_and_matching():
    sample_text = (
        "Built full-stack web apps with Python, FastAPI, React, TypeScript, MongoDB, "
        "REST APIs, Git, and strong Team Collaboration."
    )
    skills, meta = nlp_extractor.extract_skills(sample_text)
    names = {s["name"] for s in skills}
    assert {"Python", "FastAPI", "React", "TypeScript", "MongoDB", "REST APIs", "Git & GitHub", "Team Collaboration"}.issubset(names)
    assert meta["rule_based_fallback"] is True

    fake_job = {
        "_id": "507f1f77bcf86cd799439011",
        "title": "Full-Stack Role",
        "required_skills": [
            {"name": "Python", "weight": 1.5, "required": True},
            {"name": "React", "weight": 1.5, "required": True},
            {"name": "Kubernetes", "weight": 1.0, "required": True},
        ],
    }
    match = compute_job_match(list(names), fake_job)
    assert 60.0 <= match["match_score"] <= 100.0
    assert "Python" in match["matched_skills"]

    gap = build_skill_gap_analysis(
        [{"skill_name": n, "proficiency": 4} for n in names],
        fake_job,
    )
    assert gap["target_job_title"] == "Full-Stack Role"
    assert len(gap["category_metrics"]) >= 1

    tasks = generate_roadmap_tasks(gap["prioritized_gaps"], weekly_hours=10, duration_weeks=4, target_job_title="Full-Stack Role")
    assert len(tasks) >= 1


def test_interview_engine():
    questions = generate_interview_questions("Full-Stack Software Engineer", "Intermediate", 2)
    assert len(questions) == 2

    answers = [
        {
            "question_id": q["question_id"],
            "answer": "We use JWT stateless authentication with bcrypt password hashing, strict expiration, and CORS because it prevents unauthorized access.",
        }
        for q in questions
    ]
    evaluation = evaluate_interview_answers(questions, answers)
    assert evaluation["overall_score"] > 0
    assert len(evaluation["results"]) == 2
