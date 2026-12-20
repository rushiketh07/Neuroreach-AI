import type {
  DashboardSummary,
  Doctor,
  Experiment,
  ExperimentResult,
  Lead,
  OutreachGenerateResponse,
  OutreachRecord,
  Provider,
  ProviderResearch,
  ScoringConfig,
  ScoringInputs,
} from './types';

const API_BASE = (import.meta.env.VITE_API_BASE_URL || '').replace(/\/$/, '');

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: {
      ...(options.body instanceof FormData ? {} : { 'Content-Type': 'application/json' }),
      ...(options.headers || {}),
    },
    ...options,
  });

  if (!res.ok) {
    let message = `Request failed (${res.status})`;
    try {
      const errBody = await res.json();
      if (typeof errBody.detail === 'string') {
        message = errBody.detail;
      } else if (errBody.detail?.message) {
        message = `${errBody.detail.message}: ${(errBody.detail.errors || []).join('; ')}`;
      } else if (Array.isArray(errBody.detail)) {
        message = errBody.detail.map((d: any) => d.msg).join('; ');
      }
    } catch {
      // keep default message
    }
    throw new Error(message);
  }
  return res.json();
}

export const api = {
  // Dashboard
  getDashboardSummary: () => request<DashboardSummary>('/api/dashboard/summary'),
  getHealth: () => request<any>('/api/health'),

  // Providers
  listProviders: (params: { search?: string; city?: string; specialty?: string; provider_type?: string } = {}) => {
    const qs = new URLSearchParams();
    if (params.search) qs.set('search', params.search);
    if (params.city && params.city !== 'All') qs.set('city', params.city);
    if (params.specialty && params.specialty !== 'All') qs.set('specialty', params.specialty);
    if (params.provider_type && params.provider_type !== 'All') qs.set('provider_type', params.provider_type);
    const suffix = qs.toString() ? `?${qs.toString()}` : '';
    return request<Provider[]>(`/api/providers${suffix}`);
  },
  getProviderFilters: () =>
    request<{ cities: string[]; provider_types: string[]; specialties: string[] }>('/api/providers/meta/filters'),
  createProvider: (data: Partial<Provider>) =>
    request<Provider>('/api/providers', { method: 'POST', body: JSON.stringify(data) }),
  updateProvider: (id: number, data: Partial<Provider>) =>
    request<Provider>(`/api/providers/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
  deleteProvider: (id: number) =>
    request<{ deleted: boolean }>(`/api/providers/${id}`, { method: 'DELETE' }),
  importProvidersCsv: (file: File) => {
    const fd = new FormData();
    fd.append('file', file);
    return request<{ imported_count: number; skipped_count: number; errors: string[] }>('/api/providers/import/csv', {
      method: 'POST',
      body: fd,
    });
  },
  getExportCsvUrl: (params: { search?: string; city?: string; specialty?: string; provider_type?: string } = {}) => {
    const qs = new URLSearchParams();
    if (params.search) qs.set('search', params.search);
    if (params.city && params.city !== 'All') qs.set('city', params.city);
    if (params.specialty && params.specialty !== 'All') qs.set('specialty', params.specialty);
    if (params.provider_type && params.provider_type !== 'All') qs.set('provider_type', params.provider_type);
    const suffix = qs.toString() ? `?${qs.toString()}` : '';
    return `${API_BASE}/api/providers/export/csv${suffix}`;
  },

  // Doctors
  listDoctors: (providerId?: number) =>
    request<Doctor[]>(providerId ? `/api/doctors?provider_id=${providerId}` : '/api/doctors'),
  createDoctor: (data: Partial<Doctor>) =>
    request<Doctor>('/api/doctors', { method: 'POST', body: JSON.stringify(data) }),

  // AI Research
  listResearch: (providerId?: number) =>
    request<ProviderResearch[]>(providerId ? `/api/research?provider_id=${providerId}` : '/api/research'),
  analyzeProvider: (providerId: number) =>
    request<ProviderResearch>(`/api/research/analyze/${providerId}`, { method: 'POST' }),
  deleteResearch: (id: number) =>
    request<{ deleted: boolean }>(`/api/research/${id}`, { method: 'DELETE' }),

  // Leads
  getScoringConfig: () => request<ScoringConfig>('/api/leads/scoring-config'),
  listLeads: (params: { status?: string; priority?: string } = {}) => {
    const qs = new URLSearchParams();
    if (params.status && params.status !== 'All') qs.set('status', params.status);
    if (params.priority && params.priority !== 'All') qs.set('priority', params.priority);
    const suffix = qs.toString() ? `?${qs.toString()}` : '';
    return request<Lead[]>(`/api/leads${suffix}`);
  },
  createLead: (data: {
    provider_id: number;
    doctor_id?: number | null;
    lead_status?: string;
    scoring_inputs?: ScoringInputs;
    assigned_notes?: string;
    last_contact_date?: string | null;
    next_follow_up_date?: string | null;
  }) => request<Lead>('/api/leads', { method: 'POST', body: JSON.stringify(data) }),
  updateLead: (
    id: number,
    data: {
      doctor_id?: number | null;
      lead_status?: string;
      scoring_inputs?: ScoringInputs;
      assigned_notes?: string;
      last_contact_date?: string | null;
      next_follow_up_date?: string | null;
    }
  ) => request<Lead>(`/api/leads/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
  explainLead: (id: number) => request<Lead>(`/api/leads/${id}/explain`, { method: 'POST' }),
  deleteLead: (id: number) => request<{ deleted: boolean }>(`/api/leads/${id}`, { method: 'DELETE' }),

  // Outreach
  generateOutreach: (data: {
    provider_id?: number | null;
    lead_id?: number | null;
    doctor_id?: number | null;
    recipient_name: string;
    provider_name: string;
    specialty: string;
    channel: 'Email' | 'WhatsApp' | 'LinkedIn';
    purpose: string;
    verified_context: string;
    variation_seed: number;
  }) => request<OutreachGenerateResponse>('/api/outreach/generate', { method: 'POST', body: JSON.stringify(data) }),
  listOutreach: (params: { channel?: string; status?: string } = {}) => {
    const qs = new URLSearchParams();
    if (params.channel && params.channel !== 'All') qs.set('channel', params.channel);
    if (params.status && params.status !== 'All') qs.set('status', params.status);
    const suffix = qs.toString() ? `?${qs.toString()}` : '';
    return request<OutreachRecord[]>(`/api/outreach${suffix}`);
  },
  saveOutreach: (data: Partial<OutreachRecord>) =>
    request<OutreachRecord>('/api/outreach', { method: 'POST', body: JSON.stringify(data) }),
  updateOutreach: (id: number, data: Partial<OutreachRecord>) =>
    request<OutreachRecord>(`/api/outreach/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
  deleteOutreach: (id: number) => request<{ deleted: boolean }>(`/api/outreach/${id}`, { method: 'DELETE' }),

  // Experiments
  listExperiments: () => request<Experiment[]>('/api/experiments'),
  createExperiment: (data: any) =>
    request<Experiment>('/api/experiments', { method: 'POST', body: JSON.stringify(data) }),
  updateExperiment: (id: number, data: Partial<Experiment>) =>
    request<Experiment>(`/api/experiments/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
  deleteExperiment: (id: number) => request<{ deleted: boolean }>(`/api/experiments/${id}`, { method: 'DELETE' }),
  addExperimentResult: (experimentId: number, data: any) =>
    request<ExperimentResult>(`/api/experiments/${experimentId}/results`, { method: 'POST', body: JSON.stringify(data) }),
  updateExperimentResult: (resultId: number, data: any) =>
    request<ExperimentResult>(`/api/experiments/results/${resultId}`, { method: 'PUT', body: JSON.stringify(data) }),
  deleteExperimentResult: (resultId: number) =>
    request<{ deleted: boolean }>(`/api/experiments/results/${resultId}`, { method: 'DELETE' }),
  analyzeExperiment: (experimentId: number) =>
    request<Experiment>(`/api/experiments/${experimentId}/analyze`, { method: 'POST' }),
};
