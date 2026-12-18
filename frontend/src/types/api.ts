export interface UserProfile {
  id: string;
  full_name: string;
  email: string;
  target_role: string;
  university: string;
  graduation_year: number | null;
  bio: string;
  github_url: string;
  linkedin_url: string;
  preferred_skills: string[];
  created_at: string;
  updated_at: string;
}

export interface AuthTokenResponse {
  access_token: string;
  token_type: string;
  user: UserProfile;
}

export interface ExtractedSkillItem {
  name: string;
  category: string;
  skill_type: "technical" | "soft";
  confidence: number;
  source: string;
}

export interface ResumeAnalysis {
  id: string;
  filename: string;
  file_type: string;
  file_size_bytes: number;
  word_count: number;
  summary: string;
  technical_skills: string[];
  soft_skills: string[];
  extracted_skills: ExtractedSkillItem[];
  education: string[];
  experience: string[];
  projects: string[];
  extraction_engine: {
    spacy_available: boolean;
    sentence_transformers_available: boolean;
    rule_based_fallback: boolean;
    active_mode: string;
  };
  created_at: string;
}

export interface UserSkill {
  id: string;
  skill_name: string;
  category: string;
  skill_type: "technical" | "soft";
  proficiency: number;
  source: string;
  updated_at: string;
}

export interface JobSkillRequirement {
  name: string;
  weight: number;
  required: boolean;
}

export interface JobRole {
  id: string;
  title: string;
  company: string;
  category: string;
  experience_level: string;
  location: string;
  description: string;
  required_skills: JobSkillRequirement[];
  is_demo: boolean;
  created_at: string;
}

export interface SkillMatchDetail {
  skill: string;
  status: "matched" | "semantic_match" | "missing";
  weight: number;
  similarity: number;
  required: boolean;
}

export interface JobMatch {
  job_id: string;
  job_title: string;
  company: string;
  category: string;
  experience_level: string;
  match_score: number;
  base_score: number;
  semantic_bonus: number;
  matched_skills: string[];
  semantic_matched_skills: string[];
  missing_skills: string[];
  explanation: string;
  scoring_mode: string;
  details: SkillMatchDetail[];
  computed_at: string;
}

export interface LearningResource {
  title: string;
  provider: string;
  url: string;
  type: string;
}

export interface SkillGapItem {
  skill: string;
  category: string;
  priority: "High" | "Medium" | "Low";
  importance_weight: number;
  current_level: number;
  target_level: number;
  resources: LearningResource[];
}

export interface SkillGapCategoryMetric {
  category: string;
  current_score: number;
  required_score: number;
}

export interface SkillGapAnalysis {
  target_job_id: string;
  target_job_title: string;
  overall_readiness: number;
  matched_count: number;
  missing_count: number;
  prioritized_gaps: SkillGapItem[];
  category_metrics: SkillGapCategoryMetric[];
  recommendations_summary: string;
}

export interface LearningTask {
  id: string;
  roadmap_id: string;
  phase: string;
  week: number;
  order: number;
  skill: string;
  title: string;
  description: string;
  estimated_hours: number;
  priority: string;
  completed: boolean;
  resource_title: string;
  resource_url: string;
  completed_at: string | null;
}

export interface Roadmap {
  id: string;
  target_job_id: string;
  target_job_title: string;
  weekly_hours: number;
  duration_weeks: number;
  total_tasks: number;
  completed_tasks: number;
  progress_percent: number;
  tasks: LearningTask[];
  created_at: string;
}

export interface InterviewQuestion {
  question_id: string;
  topic: string;
  question: string;
  expected_keywords: string[];
  rubric_criteria: string[];
}

export interface EvaluatedQuestionResult {
  question_id: string;
  question: string;
  topic: string;
  answer: string;
  rubric_score: number;
  objective_metrics: {
    word_count: number;
    keyword_coverage_percent: number;
    has_structured_reasoning: boolean;
  };
  ai_feedback: string;
  matched_concepts: string[];
  missing_concepts: string[];
}

export interface InterviewSession {
  id: string;
  role: string;
  difficulty: string;
  overall_score: number;
  evaluation_mode: string;
  results: EvaluatedQuestionResult[];
  summary_feedback: string;
  created_at: string;
}

export interface DashboardOverview {
  is_new_user: boolean;
  stats: {
    total_skills: number;
    technical_skills: number;
    soft_skills: number;
    resumes_analyzed: number;
    average_job_match: number;
    learning_progress: number;
    completed_tasks: number;
    total_tasks: number;
    interviews_completed: number;
  };
  latest_resume: {
    id: string;
    filename: string;
    summary: string;
    technical_count: number;
    soft_count: number;
    created_at: string;
  } | null;
  recommended_roles: {
    job_id: string;
    title: string;
    category: string;
    match_score: number;
    matched_count: number;
    missing_count: number;
    is_demo: boolean;
  }[];
  top_missing_skills: { skill: string; demand_count: number }[];
  skill_categories: { category: string; count: number }[];
  recent_activity: {
    type: string;
    title: string;
    meta: string;
    timestamp: string;
  }[];
  ai_capabilities: {
    spacy_available: boolean;
    sentence_transformers_available: boolean;
    rule_based_fallback: boolean;
    active_mode: string;
  };
}

export interface ProgressAnalytics {
  total_skills: number;
  total_tasks: number;
  completed_tasks_count: number;
  category_progress: {
    category: string;
    skills_count: number;
    avg_proficiency: number;
  }[];
  resume_history: {
    id: string;
    filename: string;
    skill_count: number;
    word_count: number;
    created_at: string;
  }[];
  interview_trend: {
    id: string;
    role: string;
    difficulty: string;
    score: number;
    created_at: string;
  }[];
  completed_tasks: {
    id: string;
    title: string;
    skill: string;
    phase: string;
    completed_at: string | null;
  }[];
}
