# SkillBridge API Reference & Deployment Guide

## 1. MongoDB Atlas Setup (`skillbridge`)

1. Create a free M0 cluster in [MongoDB Atlas](https://www.mongodb.com/atlas).
2. Create a database user with read/write access and allow network access from Render / your IP.
3. Set `MONGODB_URI` in `backend/.env` and `MONGODB_DB_NAME=skillbridge`.
4. On startup, `connect_to_mongo()` initializes unique and query indexes across all 9 collections:
   - `users` (`email` unique)
   - `resumes` (`user_id`, `created_at`)
   - `skills` (`name` unique, `category`)
   - `jobs` (`title`, `category`, `is_demo`)
   - `user_skills` (`user_id` + `skill_name` unique)
   - `job_matches` (`user_id` + `job_id` unique, `match_score`)
   - `roadmaps` (`user_id`, `created_at`)
   - `learning_tasks` (`roadmap_id` + `order`, `user_id` + `completed`)
   - `interviews` (`user_id`, `created_at`)

Demo benchmark roles are seeded idempotently with `is_demo: true` and clearly labeled as benchmark roles.

## 2. REST API Endpoints (`/api`)

| Group | Method & Path | Description |
|-------|---------------|-------------|
| Health | `GET /api/health` | Service, DB connection state & active AI engine capabilities |
| Auth | `POST /api/auth/register` | Register student account (bcrypt + JWT) |
| Auth | `POST /api/auth/login` | Authenticate user and issue JWT |
| Auth | `GET /api/auth/me` | Fetch authenticated user profile |
| Profile | `GET /api/profile`, `PUT /api/profile` | View & update student academic/career profile |
| Resumes | `POST /api/resumes/upload` | Validate & parse PDF/DOCX resume, extract skills & sections |
| Resumes | `GET /api/resumes`, `GET /api/resumes/{id}`, `DELETE /api/resumes/{id}` | List, inspect, and delete user resumes |
| Skills | `GET /api/skills/catalog`, `GET /api/skills/my`, `POST /api/skills/my`, `DELETE /api/skills/my/{id}` | Browse canonical catalog & manage personal skills |
| Jobs | `GET /api/jobs`, `POST /api/jobs`, `DELETE /api/jobs/{id}` | Browse benchmark roles & add custom job descriptions |
| Matching | `POST /api/jobs/{id}/match`, `GET /api/jobs/matches/all` | Weighted match scoring + semantic relatedness explanations |
| Skill Gap | `GET /api/skill-gap/{job_id}` | Radar category metrics, prioritized missing skills & resources |
| Roadmaps | `GET /api/roadmaps`, `POST /api/roadmaps/generate`, `PATCH /api/roadmaps/tasks/{task_id}`, `DELETE /api/roadmaps/{id}` | Phased weekly roadmap generation & task progress tracking |
| Interviews | `POST /api/interviews/generate`, `POST /api/interviews/submit`, `GET /api/interviews/history` | Role-based mock interview & rubric evaluation |
| Analytics | `GET /api/analytics/dashboard`, `GET /api/analytics/progress` | Real-time dashboard metrics & longitudinal analytics |

## 3. Production Deployment

### Backend on Render (or Docker)
- A Render Blueprint is included at `render.yaml` (`rootDir: backend`, `healthCheckPath: /api/health`) and a non-root container build at `backend/Dockerfile`.
- **Root Directory:** `backend`
- **Build Command:** `pip install -r requirements.txt`
- **Start Command:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- **Environment Variables:** `ENVIRONMENT=production`, `ENABLE_DOCS=false`, `MONGODB_URI`, `MONGODB_DB_NAME=skillbridge`, `JWT_SECRET_KEY` (32+ chars), `CORS_ORIGINS=https://<your-app>.vercel.app`

### Frontend on Vercel
- **Root Directory:** `frontend`
- **Framework Preset:** Next.js
- **Environment Variable:** `NEXT_PUBLIC_API_URL=https://<your-render-backend>.onrender.com/api`
