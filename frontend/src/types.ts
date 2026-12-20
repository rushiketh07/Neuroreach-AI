export type ProviderType = 'Hospital' | 'Clinic' | 'Mental Health Centre' | 'Other';
export type VerificationStatus = 'Verified' | 'Partially Verified' | 'Unverified' | 'Illustrative Demo';
export type LeadStatus =
  | 'New'
  | 'Researching'
  | 'Qualified'
  | 'Contacted'
  | 'Interested'
  | 'Meeting Scheduled'
  | 'Partnership Discussion'
  | 'Closed'
  | 'Not Interested';
export type OutreachChannel = 'Email' | 'WhatsApp' | 'LinkedIn';
export type OutreachStatus = 'Draft' | 'Ready' | 'Sent (Logged)' | 'Replied' | 'Archived';
export type ExperimentStatus = 'Planned' | 'Active' | 'Completed' | 'Paused';

export interface Provider {
  id: number;
  provider_name: string;
  provider_type: ProviderType;
  city: string;
  locality: string | null;
  specializations: string;
  website: string | null;
  contact_details: string | null;
  source_url: string | null;
  verification_status: VerificationStatus;
  research_notes: string;
  is_demo: boolean;
  created_at: string;
  updated_at: string;
  lead_count: number;
  research_count: number;
}

export interface Doctor {
  id: number;
  provider_id: number | null;
  full_name: string;
  role_title: string | null;
  specialty: string | null;
  public_contact: string | null;
  source_url: string | null;
  verification_status: VerificationStatus;
  notes: string;
  is_demo: boolean;
  created_at: string;
  updated_at: string;
}

export interface ProviderResearch {
  id: number;
  provider_id: number;
  provider_name: string | null;
  research_date: string;
  model_used: string;
  is_ai_generated: boolean;
  provider_overview: string;
  identified_specializations: string[];
  relevant_departments: string[];
  brain_health_relevance: string;
  partnership_considerations: string;
  missing_information: string[];
  suggested_next_steps: string[];
  verified_facts: string[];
  assumptions_and_hypotheses: string[];
  raw_json: Record<string, any>;
  disclaimer: string;
  is_demo: boolean;
  created_at: string;
}

export interface ScoringInputs {
  relevant_specialization: 'unknown' | 'none' | 'adjacent' | 'primary';
  relevant_services: 'unknown' | 'none' | 'partial' | 'strong';
  location_suitability: 'unknown' | 'other_region' | 'secondary_city' | 'priority_city';
  provider_type_scale: 'unknown' | 'solo_or_small' | 'mid_clinic_or_centre' | 'hospital_or_multi_dept';
  verified_contact: 'unknown' | 'none' | 'general_only' | 'verified_department_or_dm';
  relevant_infrastructure: 'unknown' | 'none' | 'partial' | 'documented';
}

export interface ScoreBreakdownItem {
  label: string;
  selected: string;
  points_awarded: number;
  max_points: number;
  assessed: boolean;
  note: string;
}

export interface Lead {
  id: number;
  provider_id: number;
  provider_name: string | null;
  provider_city: string | null;
  provider_type: string | null;
  provider_specializations: string | null;
  doctor_id: number | null;
  doctor_name: string | null;
  doctor_role: string | null;
  lead_status: LeadStatus;
  priority_score: number;
  priority_category: string;
  scoring_inputs: ScoringInputs;
  score_breakdown: Record<string, ScoreBreakdownItem>;
  missing_info: string[];
  score_explanation: string;
  ai_explanation: string | null;
  assigned_notes: string;
  last_contact_date: string | null;
  next_follow_up_date: string | null;
  is_demo: boolean;
  created_at: string;
  updated_at: string;
}

export interface ScoringConfig {
  max_score: number;
  stages: LeadStatus[];
  disclaimer: string;
  criteria: Record<
    keyof ScoringInputs,
    {
      label: string;
      max_points: number;
      options: { value: string; points: number | null; description: string }[];
    }
  >;
}

export interface OutreachRecord {
  id: number;
  provider_id: number | null;
  lead_id: number | null;
  doctor_id: number | null;
  recipient_name: string;
  provider_name: string;
  specialty: string | null;
  channel: OutreachChannel;
  purpose: string;
  verified_context: string | null;
  subject_line: string | null;
  message_body: string;
  status: OutreachStatus;
  model_used: string;
  is_ai_generated: boolean;
  is_demo: boolean;
  created_at: string;
  updated_at: string;
}

export interface OutreachGenerateResponse {
  subject_line: string | null;
  message_body: string;
  model_used: string;
  is_ai_generated: boolean;
  compliance_notes: string[];
  fallback_reason: string | null;
}

export interface ExperimentResult {
  id: number;
  experiment_id: number;
  variant_label: string;
  variant_description: string;
  messages_sent: number;
  responses: number;
  positive_responses: number;
  meetings_scheduled: number;
  response_rate: number;
  positive_response_rate: number;
  meeting_conversion_rate: number;
  recorded_date: string;
  notes: string;
  is_demo: boolean;
  created_at: string;
  updated_at: string;
}

export interface ExperimentAnalysis {
  observed_winner: string;
  summary: string;
  possible_reasons: string[];
  limitations: string[];
  recommended_next_experiment: string;
  model_used: string;
  is_ai_generated: boolean;
  analyzed_at: string;
  fallback_reason: string | null;
}

export interface Experiment {
  id: number;
  name: string;
  hypothesis: string;
  target_audience: string;
  channel: string;
  status: ExperimentStatus;
  start_date: string | null;
  end_date: string | null;
  notes: string;
  ai_analysis: ExperimentAnalysis | null;
  ai_analysis_date: string | null;
  is_demo: boolean;
  created_at: string;
  updated_at: string;
  results: ExperimentResult[];
  totals: {
    messages_sent: number;
    responses: number;
    positive_responses: number;
    meetings_scheduled: number;
    response_rate: number;
    positive_response_rate: number;
    meeting_conversion_rate: number;
  };
}

export interface DashboardSummary {
  has_demo_data: boolean;
  demo_provider_count: number;
  metrics: {
    total_providers: number;
    total_leads: number;
    high_priority_leads: number;
    leads_contacted: number;
    positive_responses: number;
    meetings_scheduled: number;
    total_messages_sent: number;
    total_responses: number;
    overall_response_rate: number;
    total_research_reports: number;
    total_outreach_drafts: number;
  };
  providers_by_specialty: { name: string; count: number }[];
  providers_by_type: { name: string; count: number }[];
  providers_by_city: { name: string; count: number }[];
  lead_pipeline: { stage: string; count: number }[];
  recent_research: {
    id: number;
    provider_id: number;
    provider_name: string;
    research_date: string;
    model_used: string;
    is_ai_generated: boolean;
    overview_snippet: string;
    is_demo: boolean;
  }[];
  recent_outreach: {
    id: number;
    recipient_name: string;
    provider_name: string;
    channel: string;
    status: string;
    subject_line: string | null;
    is_demo: boolean;
    created_at: string;
  }[];
  system: {
    database_backend: string;
    gemini: {
      configured: boolean;
      model: string;
      sdk: string;
      mode: string;
    };
  };
}
