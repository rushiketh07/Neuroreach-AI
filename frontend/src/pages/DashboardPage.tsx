import React from 'react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
  Cell,
} from 'recharts';
import {
  Building2,
  CalendarCheck,
  Mail,
  MessageSquareHeart,
  Sparkles,
  Target,
  TrendingUp,
  Users,
} from 'lucide-react';
import type { DashboardSummary } from '../types';
import { Badge } from '../components/Badge';
import type { NavKey } from '../components/Layout';

const COLORS = ['#0f172a', '#1d6ce0', '#2563eb', '#4f46e5', '#0284c7', '#0ea5e9', '#64748b'];

interface DashboardPageProps {
  data: DashboardSummary | null;
  loading: boolean;
  onNavigate: (page: NavKey) => void;
}

export const DashboardPage: React.FC<DashboardPageProps> = ({ data, loading, onNavigate }) => {
  if (loading && !data) {
    return (
      <div className="space-y-4">
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          {[...Array(8)].map((_, i) => (
            <div key={i} className="card h-24 animate-pulse bg-slate-100" />
          ))}
        </div>
      </div>
    );
  }

  if (!data) return null;

  const { metrics } = data;
  const kpis = [
    { label: 'Total Providers', value: metrics.total_providers, icon: Building2, sub: `${data.demo_provider_count} demo labelled` },
    { label: 'BD Leads', value: metrics.total_leads, icon: Users, sub: `${metrics.high_priority_leads} high priority` },
    { label: 'High-Priority Leads', value: metrics.high_priority_leads, icon: Target, sub: 'Score ≥ 70 / 100' },
    { label: 'Leads Contacted', value: metrics.leads_contacted, icon: Mail, sub: 'Contacted+ stages' },
    { label: 'Positive Responses', value: metrics.positive_responses, icon: MessageSquareHeart, sub: `Out of ${metrics.total_messages_sent} sent` },
    { label: 'Meetings Scheduled', value: metrics.meetings_scheduled, icon: CalendarCheck, sub: 'Tracked in experiments' },
    { label: 'Response Rate', value: `${metrics.overall_response_rate}%`, icon: TrendingUp, sub: `${metrics.total_responses} / ${metrics.total_messages_sent} msgs` },
    { label: 'AI Research Reports', value: metrics.total_research_reports, icon: Sparkles, sub: `${metrics.total_outreach_drafts} outreach drafts` },
  ];

  return (
    <div className="space-y-6">
      {data.has_demo_data && (
        <div className="rounded-xl border border-amber-200 bg-amber-50/80 px-4 py-3 text-xs sm:text-sm text-amber-900 flex flex-wrap items-center justify-between gap-2">
          <div>
            <span className="font-semibold">DEMO DATA ACTIVE:</span> Metrics below are calculated live from the database, which currently includes clearly labelled illustrative provider, lead, and simulated experiment records. Do not interpret simulated figures as real outreach outcomes.
          </div>
          <Badge tone="amber">Illustrative Dataset</Badge>
        </div>
      )}

      {/* KPI Grid */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-3 sm:gap-4">
        {kpis.map(({ label, value, icon: Icon, sub }) => (
          <div key={label} className="card p-4">
            <div className="flex items-center justify-between text-slate-500">
              <span className="text-xs font-medium">{label}</span>
              <Icon className="h-4 w-4 text-slate-400" />
            </div>
            <div className="mt-2 text-2xl font-semibold tracking-tight text-slate-900">{value}</div>
            <div className="mt-1 text-[11px] text-slate-500">{sub}</div>
          </div>
        ))}
      </div>

      {/* Charts Row */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <div className="card p-5">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h2 className="text-sm font-semibold text-slate-900">Providers by Specialty</h2>
              <p className="text-xs text-slate-500">Computed from active database records</p>
            </div>
            <button onClick={() => onNavigate('market')} className="text-xs font-medium text-brand-600 hover:underline">
              View mapping
            </button>
          </div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.providers_by_specialty.slice(0, 7)} layout="vertical" margin={{ left: 10, right: 20 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" horizontal={false} />
                <XAxis type="number" allowDecimals={false} tick={{ fontSize: 11, fill: '#64748b' }} />
                <YAxis type="category" dataKey="name" width={125} tick={{ fontSize: 11, fill: '#334155' }} />
                <Tooltip contentStyle={{ fontSize: 12, borderRadius: 8, borderColor: '#e2e8f0' }} />
                <Bar dataKey="count" radius={[0, 4, 4, 0]}>
                  {data.providers_by_specialty.slice(0, 7).map((_, idx) => (
                    <Cell key={idx} fill={COLORS[idx % COLORS.length]} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="card p-5">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h2 className="text-sm font-semibold text-slate-900">Lead Pipeline Summary</h2>
              <p className="text-xs text-slate-500">Distribution across all 9 BD workflow stages</p>
            </div>
            <button onClick={() => onNavigate('leads')} className="text-xs font-medium text-brand-600 hover:underline">
              Open CRM
            </button>
          </div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.lead_pipeline} margin={{ bottom: 32, right: 12 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" vertical={false} />
                <XAxis
                  dataKey="stage"
                  angle={-30}
                  textAnchor="end"
                  interval={0}
                  tick={{ fontSize: 10, fill: '#475569' }}
                />
                <YAxis allowDecimals={false} tick={{ fontSize: 11, fill: '#64748b' }} />
                <Tooltip contentStyle={{ fontSize: 12, borderRadius: 8, borderColor: '#e2e8f0' }} />
                <Bar dataKey="count" fill="#1d6ce0" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Distribution Chips */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div className="card p-5">
          <h2 className="text-sm font-semibold text-slate-900 mb-3">Providers by Type</h2>
          <div className="grid grid-cols-2 gap-2.5">
            {data.providers_by_type.map((item) => (
              <div key={item.name} className="rounded-lg border border-slate-100 bg-slate-50 px-3 py-2 flex items-center justify-between">
                <span className="text-xs text-slate-700">{item.name}</span>
                <span className="text-sm font-semibold text-slate-900">{item.count}</span>
              </div>
            ))}
          </div>
        </div>

        <div className="card p-5">
          <h2 className="text-sm font-semibold text-slate-900 mb-3">Geographic Coverage (Cities)</h2>
          <div className="flex flex-wrap gap-2">
            {data.providers_by_city.map((c) => (
              <div key={c.name} className="rounded-full border border-slate-200 bg-white px-3 py-1 text-xs flex items-center gap-1.5">
                <span className="text-slate-700 font-medium">{c.name}</span>
                <span className="text-slate-400">·</span>
                <span className="font-semibold text-brand-600">{c.count}</span>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Recent Activity */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <div className="card p-5">
          <div className="flex items-center justify-between mb-3">
            <h2 className="text-sm font-semibold text-slate-900">Recent Research Activity</h2>
            <button onClick={() => onNavigate('research')} className="text-xs font-medium text-brand-600 hover:underline">
              Open AI Research
            </button>
          </div>
          {data.recent_research.length === 0 ? (
            <p className="text-xs text-slate-500 py-6 text-center">No research reports generated yet.</p>
          ) : (
            <div className="divide-y divide-slate-100">
              {data.recent_research.map((r) => (
                <div key={r.id} className="py-3 first:pt-0 last:pb-0">
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-xs font-semibold text-slate-900 truncate">{r.provider_name}</span>
                    <Badge tone={r.is_ai_generated ? 'emerald' : 'slate'}>
                      {r.is_ai_generated ? 'Gemini AI' : 'Fallback'}
                    </Badge>
                  </div>
                  <p className="mt-1 text-xs text-slate-600 line-clamp-2">{r.overview_snippet}</p>
                  <div className="mt-1 text-[11px] text-slate-400">
                    {new Date(r.research_date).toLocaleDateString()} · {r.model_used}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="card p-5">
          <div className="flex items-center justify-between mb-3">
            <h2 className="text-sm font-semibold text-slate-900">Recent Outreach Drafts</h2>
            <button onClick={() => onNavigate('outreach')} className="text-xs font-medium text-brand-600 hover:underline">
              Open Generator
            </button>
          </div>
          {data.recent_outreach.length === 0 ? (
            <p className="text-xs text-slate-500 py-6 text-center">No outreach drafts saved yet.</p>
          ) : (
            <div className="divide-y divide-slate-100">
              {data.recent_outreach.map((o) => (
                <div key={o.id} className="py-3 first:pt-0 last:pb-0 flex items-start justify-between gap-3">
                  <div className="min-w-0">
                    <div className="text-xs font-semibold text-slate-900 truncate">{o.recipient_name}</div>
                    <div className="text-[11px] text-slate-500 truncate">{o.provider_name}</div>
                    <div className="mt-1 text-[11px] text-slate-400">
                      {new Date(o.created_at).toLocaleDateString()}
                    </div>
                  </div>
                  <div className="flex flex-col items-end gap-1 shrink-0">
                    <Badge tone="blue">{o.channel}</Badge>
                    <Badge tone={o.is_demo ? 'amber' : 'slate'}>{o.status}</Badge>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
