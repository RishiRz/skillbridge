# SkillBridge — AI-Powered Career Guidance & Skill Gap Analysis Platform

SkillBridge is a full-stack B.Tech CSE final-year capstone web application designed to help students analyze resumes, extract technical and soft skills, evaluate job readiness, visualize skill gaps, execute personalized learning roadmaps, and practice rubric-backed mock interviews.

## Tech Stack

- **Frontend:** Next.js (App Router), React, TypeScript, Tailwind CSS, Lucide Icons, Recharts, Motion for React, next-themes
- **Backend:** Python, FastAPI, Pydantic, PyMongo Async (`AsyncMongoClient`), JWT (`PyJWT`), `bcrypt`
- **Database:** MongoDB Atlas (`skillbridge` database, 9 indexed collections)
- **Document & NLP Pipeline:** PyMuPDF (`pymupdf`), `python-docx`, curated skill dictionary + optional spaCy & Sentence Transformers with deterministic rule-based NLP fallback

## Project Structure

```text
skillbridge/
├── frontend/               # Next.js TypeScript frontend
├── backend/                # FastAPI Python backend + AI engine + pytest suite
├── docs/                   # API reference & Render/Vercel/MongoDB deployment guide
├── PROJECT_STATUS.md       # Priority progress & verification log
├── README.md
└── .gitignore
```

## Quick Start (Local Development)

### 1. Backend Setup (FastAPI)

```bash
cd backend
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
# source .venv/bin/activate

pip install -r requirements.txt
copy .env.example .env   # Configure MONGODB_URI and JWT_SECRET_KEY
uvicorn app.main:app --reload --port 8000
```

Interactive OpenAPI docs are available at `http://localhost:8000/docs`.

### 2. Frontend Setup (Next.js)

```bash
cd frontend
npm install
copy .env.example .env.local   # NEXT_PUBLIC_API_URL=http://localhost:8000/api
npm run dev
```

Open `http://localhost:3000`.

## Running Checks & Tests

```bash
# Backend unit & API integration tests (uses an isolated in-memory test DB)
cd backend
.venv\Scripts\pytest.exe -v

# Frontend lint & production build
cd frontend
npm run lint
npm run build
```

## Environment Variables

See `backend/.env.example` and `frontend/.env.example`. Never commit real `.env` files or MongoDB credentials.

## Documentation

- [API & Deployment Guide](docs/API_AND_DEPLOYMENT.md)
- [Project Status](PROJECT_STATUS.md)
