export type OrgRole = "owner" | "admin" | "recruiter" | "interviewer";
export type JobStatus = "draft" | "published" | "paused" | "closed" | "archived";
export type WorkMode = "onsite" | "hybrid" | "remote";
export type EmploymentType = "full_time" | "part_time" | "contract" | "internship";
export type ApplicationStage =
  | "applied"
  | "screening"
  | "shortlisted"
  | "interview"
  | "selected"
  | "rejected"
  | "withdrawn";

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}

export interface UserSummary {
  id: string;
  email: string;
  full_name: string;
  auth_provider?: string;
  avatar_url?: string | null;
  is_active: boolean;
  last_login_at: string | null;
}

export interface OrganizationSummary {
  id: string;
  name: string;
  slug: string;
  industry: string | null;
  size_band: string | null;
  default_timezone: string;
  default_currency: string;
  retention_days: number;
  autopilot_enabled?: boolean;
  email_sender_name?: string | null;
  email_reply_to?: string | null;
  custom_smtp_enabled?: boolean;
  custom_smtp_host?: string | null;
  custom_smtp_port?: number;
  custom_smtp_username?: string | null;
  custom_smtp_from_email?: string | null;
  custom_smtp_use_tls?: boolean;
  custom_smtp_password_set?: boolean;
}

export interface AuthContext {
  user: UserSummary;
  organization: OrganizationSummary;
  role: OrgRole;
  memberships: Array<{
    organization_id: string;
    organization_name: string;
    organization_slug: string;
    role: OrgRole;
  }>;
}

export interface AuthTokenResponse extends AuthContext {
  access_token: string;
  token_type: string;
}

export interface JobRequirement {
  id?: string;
  category: "skill" | "experience" | "education" | "responsibility" | "certification" | "other";
  label: string;
  description?: string | null;
  importance: "required" | "preferred";
  weight: number;
  sort_order?: number;
}

export interface JobItem {
  id: string;
  organization_id: string;
  title: string;
  department: string | null;
  location: string | null;
  work_mode: WorkMode;
  employment_type: EmploymentType;
  experience_min_years: number | null;
  experience_max_years: number | null;
  salary_min: number | null;
  salary_max: number | null;
  currency: string;
  description: string;
  responsibilities: string | null;
  qualifications: string | null;
  application_instructions: string | null;
  status: JobStatus;
  revision: number;
  published_at: string | null;
  closing_date: string | null;
  created_at: string;
  updated_at: string;
  requirements: JobRequirement[];
  application_count: number;
}

export interface CandidateApplicationBrief {
  id: string;
  job_id: string;
  job_title: string;
  stage: ApplicationStage;
  stage_updated_at: string;
}

export interface CandidateItem {
  id: string;
  organization_id: string;
  full_name: string;
  email: string;
  phone: string | null;
  location: string | null;
  current_title: string | null;
  total_experience_years: number | null;
  linkedin_url: string | null;
  portfolio_url: string | null;
  summary: string | null;
  skills: string[];
  source: string;
  consent_given: boolean;
  consent_at: string | null;
  manually_edited: boolean;
  created_at: string;
  updated_at: string;
  applications: CandidateApplicationBrief[];
}

export interface ApplicationItem {
  id: string;
  organization_id: string;
  job_id: string;
  job_title: string;
  candidate_id: string;
  candidate_name: string;
  candidate_email: string;
  candidate_title: string | null;
  candidate_location: string | null;
  stage: ApplicationStage;
  source: string;
  cover_note: string | null;
  recruiter_notes: string | null;
  decision_reason: string | null;
  stage_updated_at: string;
  created_at: string;
  updated_at: string;
  autopilot_actions?: string[];
}

export interface MemberItem {
  id: string;
  user_id: string;
  email: string;
  full_name: string;
  role: OrgRole;
  is_active: boolean;
  joined_at: string;
}

export interface InvitationItem {
  id: string;
  email: string;
  role: OrgRole;
  status: string;
  expires_at: string;
  created_at: string;
  dev_invite_token?: string;
}

export interface ActivityLogItem {
  id: string;
  entity_type: string;
  entity_id: string;
  action: string;
  meta: Record<string, unknown>;
  created_at: string;
}

export interface AnalyticsOverview {
  total_jobs: number;
  active_jobs: number;
  draft_jobs: number;
  total_candidates: number;
  total_applications: number;
  interviews_stage_count: number;
  selected_count: number;
  stage_breakdown: Array<{ stage: ApplicationStage; count: number }>;
  top_jobs: Array<{
    job_id: string;
    title: string;
    status: JobStatus;
    department: string | null;
    application_count: number;
  }>;
  recent_activity: ActivityLogItem[];
  ai_provider_mode: string;
}

export type CommunicationType =
  | "application_confirmation"
  | "interview_invitation"
  | "interview_reminder"
  | "follow_up"
  | "status_update";

export type CommunicationStatus =
  | "draft"
  | "approved"
  | "sent_sandbox"
  | "sent"
  | "failed"
  | "copied"
  | "cancelled";

export interface CommunicationItem {
  id: string;
  organization_id: string;
  application_id: string;
  job_title: string;
  candidate_name: string;
  recipient_email: string;
  comm_type: CommunicationType;
  subject: string;
  body_draft: string;
  status: CommunicationStatus;
  source_origin: string;
  placeholders_to_verify: string[];
  approved_by_id: string | null;
  approved_at: string | null;
  sent_at: string | null;
  delivery_error?: string | null;
  created_at: string;
}

export interface EmailConfigStatus {
  email_backend: string;
  mode?: "custom_smtp" | "platform_smtp" | "sandbox";
  smtp_configured: boolean;
  from_email: string | null;
  from_name?: string;
  reply_to?: string | null;
}

export interface DetailedAnalytics {
  total_applications: number;
  selected_count: number;
  avg_time_to_hire_days: number | null;
  funnel: Array<{
    stage: ApplicationStage;
    count: number;
    conversion_pct: number;
    avg_days_in_stage: number | null;
  }>;
  applications_by_date: Array<{ date: string; count: number }>;
  applications_by_job: Array<{
    job_id: string;
    title: string;
    status: JobStatus;
    department: string | null;
    application_count: number;
  }>;
  ai_usage: {
    total_runs: number;
    completed_runs: number;
    failed_runs: number;
    total_input_tokens: number;
    total_output_tokens: number;
    by_provider: Array<{
      provider: string;
      runs: number;
      input_tokens: number;
      output_tokens: number;
    }>;
    by_task: Array<{ task_type: string; runs: number }>;
  };
}

export type OnboardingStatus = "pending" | "in_progress" | "completed" | "deferred";

export interface OnboardingChecklistItem {
  id: string;
  label: string;
  completed: boolean;
}

export interface OnboardingRecordItem {
  id: string;
  organization_id: string;
  application_id: string;
  candidate_name: string;
  job_title: string;
  joining_date: string | null;
  status: OnboardingStatus;
  checklist: OnboardingChecklistItem[];
  offer_draft: string;
  created_at: string;
  updated_at: string;
}
