export type RoleType = 'candidate' | 'recruiter' | 'admin';

export interface UserProfile {
  headline?: string | null;
  bio?: string | null;
  phone?: string | null;
  location?: string | null;
  linkedin_url?: string | null;
  github_url?: string | null;
  portfolio_url?: string | null;
  years_experience: number;
  preferred_locations?: string | null;
  preferred_job_types?: string | null;
  theme_preference: 'light' | 'dark';
}

export interface RecruiterRecord {
  id: number;
  company_name: string;
  company_website?: string | null;
  company_description?: string | null;
  department?: string | null;
  is_verified: boolean;
}

export interface User {
  id: number;
  email: string;
  full_name: string;
  role: RoleType;
  is_active: boolean;
  is_verified: boolean;
  created_at: string;
  profile?: UserProfile | null;
  recruiter_record?: RecruiterRecord | null;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
  expires_in: number;
  user: User;
}

export interface ExtractedSkill {
  id: number;
  skill_name: string;
  category: string;
  confidence: number;
  source_section: string;
}

export interface ResumeAnalysis {
  id: number;
  resume_id: number;
  overall_score: number;
  skills_score: number;
  experience_score: number;
  education_score: number;
  keyword_score: number;
  ats_score: number;
  structure_score: number;
  estimated_years_experience: number;
  word_count: number;
  summary_text: string;
  formatting_feedback: string[];
  missing_skills: string[];
  improvement_suggestions: string[];
  ats_indicators: Record<string, boolean>;
  disclaimer: string;
  analyzed_at: string;
}

export interface ResumeSummary {
  id: number;
  original_filename: string;
  file_type: string;
  file_size_bytes: number;
  is_primary: boolean;
  created_at: string;
  updated_at: string;
  skill_count: number;
  overall_score?: number | null;
  ats_score?: number | null;
}

export interface ResumeDetail {
  id: number;
  user_id: number;
  original_filename: string;
  file_type: string;
  file_size_bytes: number;
  is_primary: boolean;
  parsed_data: {
    contact?: Record<string, string | null>;
    summary?: string;
    education?: Array<{ entry: string; year: string }>;
    experience?: string[];
    projects?: string[];
    certifications?: string[];
    sections_detected?: string[];
    estimated_years_experience?: number;
    word_count?: number;
    skills_summary?: { technical: string[]; soft: string[] };
  };
  extracted_skills: ExtractedSkill[];
  analysis?: ResumeAnalysis | null;
  created_at: string;
  updated_at: string;
}

export interface ImprovementAssistant {
  provider: string;
  non_fabrication_notice: string;
  summary_suggestion: string;
  missing_keywords: string[];
  skill_recommendations: string[];
  project_recommendations: string[];
  experience_improvements: string[];
  job_tailoring_checklist: string[];
}

export interface JobSkill {
  id: number;
  skill_name: string;
  is_required: boolean;
  weight: number;
}

export interface Job {
  id: number;
  recruiter_id: number;
  title: string;
  company: string;
  description: string;
  requirements?: string | null;
  location: string;
  is_remote: boolean;
  employment_type: string;
  experience_min: number;
  experience_max: number;
  salary_min?: number | null;
  salary_max?: number | null;
  currency: string;
  is_active: boolean;
  posted_date: string;
  application_deadline?: string | null;
  skills: JobSkill[];
  application_count: number;
  is_saved: boolean;
  has_applied: boolean;
}

export interface JobMatch {
  id: number;
  resume_id: number;
  job_id: number;
  overall_score: number;
  tfidf_score: number;
  semantic_score: number;
  skill_match_score: number;
  experience_score: number;
  matched_skills: string[];
  missing_skills: string[];
  explanation: string;
  algorithm_version: string;
  computed_at: string;
  job?: Job | null;
}

export interface Application {
  id: number;
  job_id: number;
  candidate_id: number;
  resume_id?: number | null;
  status: string;
  match_score?: number | null;
  cover_letter?: string | null;
  recruiter_notes?: string | null;
  applied_at: string;
  updated_at: string;
  job_title?: string | null;
  company?: string | null;
  location?: string | null;
  candidate_name?: string | null;
  candidate_email?: string | null;
  candidate_headline?: string | null;
  candidate_skills: string[];
  resume_score?: number | null;
}

export interface NotificationItem {
  id: number;
  title: string;
  message: string;
  notification_type: string;
  link?: string | null;
  is_read: boolean;
  created_at: string;
}

export interface ActivityLogItem {
  id: number;
  user_id?: number | null;
  user_email?: string | null;
  action: string;
  entity_type?: string | null;
  entity_id?: number | null;
  details: Record<string, unknown>;
  created_at: string;
}

export interface CandidateDashboard {
  resume_score?: number | null;
  ats_score?: number | null;
  uploaded_resumes: number;
  recommended_jobs_count: number;
  applications_submitted: number;
  shortlisted_count: number;
  saved_jobs_count: number;
  unread_notifications: number;
  skills_breakdown: Array<{ category: string; count: number }>;
  score_dimensions: Array<{ metric: string; score: number }>;
  application_status_counts: Array<{ status: string; count: number }>;
  top_matches: Array<{
    job_id: number;
    title: string;
    company: string;
    location: string;
    overall_score: number;
    skill_match_score: number;
    missing_count: number;
  }>;
  recent_activities: ActivityLogItem[];
}

export interface RecruiterDashboard {
  active_jobs: number;
  total_jobs: number;
  total_applications: number;
  shortlisted_candidates: number;
  interviews_scheduled: number;
  average_match_score: number;
  application_pipeline: Array<{ stage: string; count: number }>;
  top_candidates: Array<{
    application_id: number;
    candidate_name: string;
    candidate_email: string;
    job_title: string;
    match_score?: number | null;
    status: string;
    applied_at: string;
  }>;
  jobs_overview: Array<{
    id: number;
    title: string;
    company: string;
    location: string;
    is_active: boolean;
    application_count: number;
    shortlisted: number;
  }>;
  recent_activities: ActivityLogItem[];
}

export interface AdminDashboard {
  total_users: number;
  total_candidates: number;
  total_recruiters: number;
  total_admins: number;
  active_jobs: number;
  total_jobs: number;
  total_resumes: number;
  total_applications: number;
  role_distribution: Array<{ role: string; count: number }>;
  application_distribution: Array<{ status: string; count: number }>;
  recent_activities: ActivityLogItem[];
  avg_resume_score?: number | null;
}
