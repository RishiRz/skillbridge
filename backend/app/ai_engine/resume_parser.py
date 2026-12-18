import io
import re
from typing import Dict, List
import pymupdf
from docx import Document


SECTION_PATTERNS = {
    "education": re.compile(r"^(education|academic background|academics|qualifications)\b", re.IGNORECASE),
    "experience": re.compile(r"^(experience|work experience|professional experience|internships?|employment)\b", re.IGNORECASE),
    "projects": re.compile(r"^(projects?|academic projects?|key projects?|personal projects?)\b", re.IGNORECASE),
    "skills": re.compile(r"^(skills?|technical skills?|core competencies|technologies)\b", re.IGNORECASE),
    "summary": re.compile(r"^(summary|profile|objective|about me)\b", re.IGNORECASE),
}


def extract_text_from_pdf(file_bytes: bytes) -> str:
    """Extract clean plain text from a PDF using PyMuPDF."""
    text_chunks: List[str] = []
    with pymupdf.open(stream=file_bytes, filetype="pdf") as doc:
        for page in doc:
            page_text = page.get_text("text")
            if page_text:
                text_chunks.append(page_text.strip())
    return "\n".join(text_chunks).strip()


def extract_text_from_docx(file_bytes: bytes) -> str:
    """Extract paragraphs and table cells from a DOCX file using python-docx."""
    doc = Document(io.BytesIO(file_bytes))
    lines: List[str] = []
    for paragraph in doc.paragraphs:
        txt = paragraph.text.strip()
        if txt:
            lines.append(txt)
    for table in doc.tables:
        for row in table.rows:
            row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
            if row_text:
                lines.append(row_text)
    return "\n".join(lines).strip()


def extract_resume_text(file_bytes: bytes, file_ext: str) -> str:
    """Dispatch text extraction by validated extension."""
    if file_ext == ".pdf":
        return extract_text_from_pdf(file_bytes)
    if file_ext == ".docx":
        return extract_text_from_docx(file_bytes)
    raise ValueError(f"Unsupported file extension: {file_ext}")


def parse_resume_sections(text: str) -> Dict[str, object]:
    """Identify education, experience, projects, and summary snippets from resume text."""
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    buckets: Dict[str, List[str]] = {
        "education": [],
        "experience": [],
        "projects": [],
        "summary": [],
    }
    current_section: str | None = None

    for line in lines:
        cleaned = re.sub(r"[:\-–—•]+$", "", line).strip()
        matched_heading = None
        if len(cleaned.split()) <= 5:
            for section_name, pattern in SECTION_PATTERNS.items():
                if pattern.match(cleaned):
                    matched_heading = section_name
                    break

        if matched_heading:
            current_section = matched_heading if matched_heading in buckets else None
            continue

        if current_section in buckets and len(buckets[current_section]) < 12:
            buckets[current_section].append(line)

    # Heuristic fallback if headings were not explicit
    if not buckets["education"]:
        edu_hits = [
            line for line in lines
            if re.search(r"\b(B\.?Tech|B\.?E\.?|B\.?Sc|M\.?Tech|M\.?Sc|Bachelor|Master|University|College|CGPA|GPA)\b", line, re.IGNORECASE)
        ]
        buckets["education"] = edu_hits[:5]

    if not buckets["experience"]:
        exp_hits = [
            line for line in lines
            if re.search(r"\b(Intern|Developer|Engineer|Analyst|Built|Designed|Implemented|Led)\b", line, re.IGNORECASE)
        ]
        buckets["experience"] = exp_hits[:6]

    word_count = len(re.findall(r"\b\w+\b", text))
    summary_text = " ".join(buckets["summary"][:3]) if buckets["summary"] else (
        f"Parsed {word_count} words across {len(lines)} lines. "
        f"Detected {len(buckets['education'])} education entries, "
        f"{len(buckets['experience'])} experience highlights, and {len(buckets['projects'])} project items."
    )

    return {
        "word_count": word_count,
        "summary": summary_text[:500],
        "education": buckets["education"],
        "experience": buckets["experience"],
        "projects": buckets["projects"],
    }
