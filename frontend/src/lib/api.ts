import type {
  AuthTokenResponse,
  DashboardOverview,
  InterviewQuestion,
  InterviewSession,
  JobMatch,
  JobRole,
  LearningTask,
  ProgressAnalytics,
  ResumeAnalysis,
  Roadmap,
  SkillGapAnalysis,
  UserProfile,
  UserSkill,
} from "@/types/api";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "https://skillbridge-api-ctmm.onrender.com/api";
const TOKEN_KEY = "skillbridge_token";

export function getStoredToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem(TOKEN_KEY);
}

export function setStoredToken(token: string | null): void {
  if (typeof window === "undefined") return;
  if (token) {
    localStorage.setItem(TOKEN_KEY, token);
  } else {
    localStorage.removeItem(TOKEN_KEY);
  }
}

export class ApiError extends Error {
  status: number;
  constructor(message: string, status: number) {
    super(message);
    this.status = status;
  }
}

async function request<T>(
  path: string,
  options: RequestInit = {},
  timeoutMs = 15000
): Promise<T> {
  const token = getStoredToken();
  const headers = new Headers(options.headers);
  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }
  if (!(options.body instanceof FormData) && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }

  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeoutMs);

  let res: Response;
  try {
    res = await fetch(`${API_BASE}${path}`, {
      ...options,
      headers,
      signal: options.signal ?? controller.signal,
    });
  } catch (err) {
    if (err instanceof DOMException && err.name === "AbortError") {
      throw new ApiError("Request timed out. Please check your connection and try again.", 408);
    }
    throw new ApiError("Unable to reach SkillBridge API server.", 503);
  } finally {
    clearTimeout(timer);
  }

  if (!res.ok) {
    if (res.status === 401 && !path.startsWith("/auth/")) {
      setStoredToken(null);
    }
    let detail = `Request failed (${res.status})`;
    try {
      const errBody = await res.json();
      if (typeof errBody?.detail === "string") {
        detail = errBody.detail;
      }
    } catch {
      // ignore non-json body
    }
    throw new ApiError(detail, res.status);
  }

  if (res.status === 204) {
    return undefined as T;
  }
  return res.json() as Promise<T>;
}

export const api = {
  // Auth
  register: (payload: {
    full_name: string;
    email: string;
    password: string;
    target_role?: string;
    university?: string;
    graduation_year?: number;
  }) =>
    request<AuthTokenResponse>("/auth/register", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  login: (payload: { email: string; password: string }) =>
    request<AuthTokenResponse>("/auth/login", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  getMe: () => request<UserProfile>("/auth/me"),

  // Profile
  getProfile: () => request<UserProfile>("/profile"),
  updateProfile: (payload: Partial<UserProfile>) =>
    request<UserProfile>("/profile", {
      method: "PUT",
      body: JSON.stringify(payload),
    }),

  // Resumes
  uploadResume: (file: File) => {
    const formData = new FormData();
    formData.append("file", file);
    return request<ResumeAnalysis>(
      "/resumes/upload",
      {
        method: "POST",
        body: formData,
      },
      30000
    );
  },
  listResumes: () => request<ResumeAnalysis[]>("/resumes"),
  deleteResume: (id: string) =>
    request<void>(`/resumes/${id}`, { method: "DELETE" }),

  // Skills
  getMySkills: () => request<UserSkill[]>("/skills/my"),
  upsertSkill: (payload: {
    skill_name: string;
    category?: string;
    skill_type: "technical" | "soft";
    proficiency: number;
  }) =>
    request<UserSkill>("/skills/my", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  deleteSkill: (id: string) =>
    request<void>(`/skills/my/${id}`, { method: "DELETE" }),

  // Jobs & Matching
  listJobs: (params?: { category?: string; search?: string }) => {
    const qs = new URLSearchParams();
    if (params?.category && params.category !== "All") qs.set("category", params.category);
    if (params?.search) qs.set("search", params.search);
    const suffix = qs.toString() ? `?${qs.toString()}` : "";
    return request<JobRole[]>(`/jobs${suffix}`);
  },
  createJob: (payload: {
    title: string;
    company: string;
    category: string;
    experience_level: string;
    location: string;
    description: string;
  }) =>
    request<JobRole>("/jobs", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  deleteJob: (jobId: string) =>
    request<void>(`/jobs/${jobId}`, { method: "DELETE" }),
  matchJob: (jobId: string) =>
    request<JobMatch>(`/jobs/${jobId}/match`, { method: "POST" }),
  matchAllJobs: (sortBy: "score_desc" | "score_asc" | "title" = "score_desc") =>
    request<JobMatch[]>(`/jobs/matches/all?sort_by=${sortBy}`),

  // Skill Gap
  getSkillGap: (jobId: string) => request<SkillGapAnalysis>(`/skill-gap/${jobId}`),

  // Roadmaps
  listRoadmaps: () => request<Roadmap[]>("/roadmaps"),
  generateRoadmap: (payload: {
    target_job_id: string;
    weekly_hours: number;
    duration_weeks: number;
  }) =>
    request<Roadmap>("/roadmaps/generate", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  toggleTask: (taskId: string, completed: boolean) =>
    request<LearningTask>(`/roadmaps/tasks/${taskId}`, {
      method: "PATCH",
      body: JSON.stringify({ completed }),
    }),
  deleteRoadmap: (roadmapId: string) =>
    request<void>(`/roadmaps/${roadmapId}`, { method: "DELETE" }),

  // Mock Interviews
  generateInterview: (payload: {
    role: string;
    difficulty: "Beginner" | "Intermediate" | "Advanced";
    question_count: number;
  }) =>
    request<InterviewQuestion[]>("/interviews/generate", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  submitInterview: (payload: {
    role: string;
    difficulty: string;
    questions: InterviewQuestion[];
    answers: { question_id: string; answer: string }[];
  }) =>
    request<InterviewSession>("/interviews/submit", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  getInterviewHistory: () => request<InterviewSession[]>("/interviews/history"),

  // Analytics
  getDashboard: () => request<DashboardOverview>("/analytics/dashboard"),
  getProgress: () => request<ProgressAnalytics>("/analytics/progress"),
};
