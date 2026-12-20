import React, { useEffect, useState } from 'react';
import { AlertTriangle, CheckCircle2, Code2, Sparkles, Trash2 } from 'lucide-react';
import { api } from '../api';
import type { Provider, ProviderResearch } from '../types';
import { Badge } from '../components/Badge';
import { ConfirmModal } from '../components/ConfirmModal';
import { EmptyState, ErrorBanner } from '../components/EmptyState';

interface AIResearchPageProps {
  initialProviderId?: number | null;
  onDataChanged: () => void;
}

export const AIResearchPage: React.FC<AIResearchPageProps> = ({ initialProviderId, onDataChanged }) => {
  const [providers, setProviders] = useState<Provider[]>([]);
  const [reports, setReports] = useState<ProviderResearch[]>([]);
  const [selectedProviderId, setSelectedProviderId] = useState<number | ''>(initialProviderId || '');
  const [activeReport, setActiveReport] = useState<ProviderResearch | null>(null);
  const [showJson, setShowJson] = useState(false);

  const [loading, setLoading] = useState(true);
  const [analyzing, setAnalyzing] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [deleteTarget, setDeleteTarget] = useState<ProviderResearch | null>(null);

  const loadAll = async () => {
    setLoading(true);
    try {
      const [pList, rList] = await Promise.all([api.listProviders(), api.listResearch()]);
      setProviders(pList);
      setReports(rList);
      if (initialProviderId) {
        setSelectedProviderId(initialProviderId);
        const match = rList.find((r) => r.provider_id === initialProviderId);
        if (match) setActiveReport(match);
      } else if (!selectedProviderId && pList.length > 0) {
        setSelectedProviderId(pList[0].id);
      }
      if (!activeReport && rList.length > 0 && !initialProviderId) {
        setActiveReport(rList[0]);
      }
    } catch (err: any) {
      setError(err.message || 'Failed to load research data');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadAll();
  }, [initialProviderId]);

  const handleAnalyze = async () => {
    if (!selectedProviderId) return;
    setAnalyzing(true);
    setError(null);
    try {
      const created = await api.analyzeProvider(Number(selectedProviderId));
      setReports((prev) => [created, ...prev]);
      setActiveReport(created);
      onDataChanged();
    } catch (err: any) {
      setError(err.message || 'Analysis failed');
    } finally {
      setAnalyzing(false);
    }
  };

  const handleDeleteReport = async () => {
    if (!deleteTarget) return;
    try {
      await api.deleteResearch(deleteTarget.id);
      const updated = reports.filter((r) => r.id !== deleteTarget.id);
      setReports(updated);
      if (activeReport?.id === deleteTarget.id) {
        setActiveReport(updated[0] || null);
      }
      setDeleteTarget(null);
      onDataChanged();
    } catch (err: any) {
      setError(err.message || 'Failed to delete report');
    }
  };

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="text-lg font-semibold text-slate-900">AI-Powered Provider Research</h2>
          <p className="text-xs text-slate-500">
            Structured JSON analysis via Google Gemini SDK (or deterministic record-grounded fallback when API key is unset).
          </p>
        </div>
      </div>

      {/* Selector & Analyze Bar */}
      <div className="card p-4 flex flex-col sm:flex-row sm:items-end gap-3">
        <div className="flex-1">
          <label className="label">Select Healthcare Provider</label>
          <select
            className="input"
            value={selectedProviderId}
            onChange={(e) => setSelectedProviderId(e.target.value ? Number(e.target.value) : '')}
          >
            {providers.map((p) => (
              <option key={p.id} value={p.id}>
                {p.provider_name} ({p.city} — {p.verification_status})
              </option>
            ))}
          </select>
        </div>
        <button
          className="btn-accent h-[38px]"
          disabled={!selectedProviderId || analyzing}
          onClick={handleAnalyze}
        >
          <Sparkles className="h-4 w-4" />
          {analyzing ? 'Analyzing Record...' : 'Analyze Provider'}
        </button>
      </div>

      {error && <ErrorBanner message={error} onDismiss={() => setError(null)} />}

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
        {/* Saved Reports List */}
        <div className="card p-4 space-y-3 h-fit">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-semibold text-slate-900">Saved Research Reports ({reports.length})</h3>
          </div>
          {loading ? (
            <div className="h-32 animate-pulse bg-slate-100 rounded-lg" />
          ) : reports.length === 0 ? (
            <p className="text-xs text-slate-500 py-6 text-center">No saved reports yet. Click Analyze Provider.</p>
          ) : (
            <div className="space-y-2 max-h-[540px] overflow-y-auto pr-1">
              {reports.map((r) => {
                const active = activeReport?.id === r.id;
                return (
                  <button
                    key={r.id}
                    onClick={() => {
                      setActiveReport(r);
                      setShowJson(false);
                    }}
                    className={`w-full text-left rounded-lg border p-3 transition-colors ${
                      active
                        ? 'border-brand-500 bg-brand-50/50'
                        : 'border-slate-200 bg-white hover:bg-slate-50'
                    }`}
                  >
                    <div className="flex items-start justify-between gap-2">
                      <span className="text-xs font-semibold text-slate-900 line-clamp-1">{r.provider_name}</span>
                      <Badge tone={r.is_ai_generated ? 'emerald' : 'amber'}>
                        {r.is_ai_generated ? 'Gemini' : 'Fallback'}
                      </Badge>
                    </div>
                    <div className="mt-1 text-[11px] text-slate-500">
                      {new Date(r.research_date).toLocaleString()}
                    </div>
                  </button>
                );
              })}
            </div>
          )}
        </div>

        {/* Active Report Detail */}
        <div className="lg:col-span-2 space-y-4">
          {!activeReport ? (
            <EmptyState
              title="Select or generate a research report"
              description="Choose a provider above and click Analyze Provider to generate a structured JSON brief strictly grounded in supplied fields."
            />
          ) : (
            <div className="card p-5 space-y-5">
              <div className="flex flex-wrap items-start justify-between gap-3 border-b border-slate-100 pb-4">
                <div>
                  <div className="flex flex-wrap items-center gap-2">
                    <h3 className="text-base font-semibold text-slate-900">{activeReport.provider_name}</h3>
                    {activeReport.is_demo && <Badge tone="amber">DEMO RECORD</Badge>}
                    <Badge tone={activeReport.is_ai_generated ? 'emerald' : 'slate'}>
                      {activeReport.is_ai_generated ? `Gemini (${activeReport.model_used})` : 'Deterministic Fallback'}
                    </Badge>
                  </div>
                  <div className="mt-1 text-xs text-slate-500">
                    Research date: {new Date(activeReport.research_date).toLocaleString()}
                  </div>
                </div>
                <div className="flex items-center gap-2">
                  <button className="btn-secondary text-xs py-1.5" onClick={() => setShowJson(!showJson)}>
                    <Code2 className="h-3.5 w-3.5" /> {showJson ? 'Formatted View' : 'View JSON'}
                  </button>
                  <button className="btn-danger py-1.5" onClick={() => setDeleteTarget(activeReport)}>
                    <Trash2 className="h-3.5 w-3.5" />
                  </button>
                </div>
              </div>

              {!activeReport.is_ai_generated && (
                <div className="rounded-lg border border-amber-200 bg-amber-50 px-3.5 py-2.5 text-xs text-amber-900 flex items-start gap-2">
                  <AlertTriangle className="h-4 w-4 shrink-0 mt-0.5 text-amber-600" />
                  <div>
                    <span className="font-semibold">Fallback Mode Active:</span>{' '}
                    {activeReport.raw_json?.fallback_reason ||
                      'GEMINI_API_KEY is not configured. Showing structured deterministic extraction grounded strictly in the provider record.'}
                  </div>
                </div>
              )}

              {showJson ? (
                <pre className="rounded-lg bg-slate-900 text-slate-100 p-4 text-xs overflow-x-auto leading-relaxed">
                  {JSON.stringify(activeReport.raw_json, null, 2)}
                </pre>
              ) : (
                <div className="space-y-4 text-sm">
                  <section>
                    <h4 className="text-xs font-semibold uppercase tracking-wide text-slate-500 mb-1">
                      1. Provider Overview
                    </h4>
                    <p className="text-slate-800 leading-relaxed">{activeReport.provider_overview}</p>
                  </section>

                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                    <section className="rounded-lg bg-slate-50 border border-slate-100 p-3.5">
                      <h4 className="text-xs font-semibold uppercase tracking-wide text-slate-500 mb-2">
                        2. Identified Specializations
                      </h4>
                      <div className="flex flex-wrap gap-1.5">
                        {activeReport.identified_specializations.map((s, i) => (
                          <Badge key={i} tone="blue">{s}</Badge>
                        ))}
                      </div>
                    </section>
                    <section className="rounded-lg bg-slate-50 border border-slate-100 p-3.5">
                      <h4 className="text-xs font-semibold uppercase tracking-wide text-slate-500 mb-2">
                        3. Relevant Departments
                      </h4>
                      <div className="flex flex-wrap gap-1.5">
                        {activeReport.relevant_departments.map((d, i) => (
                          <Badge key={i} tone="indigo">{d}</Badge>
                        ))}
                      </div>
                    </section>
                  </div>

                  <section>
                    <h4 className="text-xs font-semibold uppercase tracking-wide text-slate-500 mb-1">
                      4. Potential Relevance to Brain Health
                    </h4>
                    <p className="text-slate-700 leading-relaxed">{activeReport.brain_health_relevance}</p>
                  </section>

                  <section>
                    <h4 className="text-xs font-semibold uppercase tracking-wide text-slate-500 mb-1">
                      5. Institutional Partnership Considerations
                    </h4>
                    <p className="text-slate-700 leading-relaxed">{activeReport.partnership_considerations}</p>
                  </section>

                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <section className="rounded-lg border border-emerald-200 bg-emerald-50/40 p-3.5">
                      <h4 className="text-xs font-semibold uppercase tracking-wide text-emerald-800 mb-2 flex items-center gap-1.5">
                        <CheckCircle2 className="h-3.5 w-3.5" /> Verified / Supplied Facts
                      </h4>
                      <ul className="list-disc pl-4 space-y-1 text-xs text-slate-700">
                        {activeReport.verified_facts.map((f, i) => <li key={i}>{f}</li>)}
                      </ul>
                    </section>
                    <section className="rounded-lg border border-amber-200 bg-amber-50/40 p-3.5">
                      <h4 className="text-xs font-semibold uppercase tracking-wide text-amber-800 mb-2 flex items-center gap-1.5">
                        <AlertTriangle className="h-3.5 w-3.5" /> Assumptions &amp; Hypotheses
                      </h4>
                      <ul className="list-disc pl-4 space-y-1 text-xs text-slate-700">
                        {activeReport.assumptions_and_hypotheses.map((a, i) => <li key={i}>{a}</li>)}
                      </ul>
                    </section>
                  </div>

                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <section className="rounded-lg border border-slate-200 p-3.5">
                      <h4 className="text-xs font-semibold uppercase tracking-wide text-slate-500 mb-2">
                        6. Missing Information (Unknown)
                      </h4>
                      <ul className="list-disc pl-4 space-y-1 text-xs text-slate-700">
                        {activeReport.missing_information.map((m, i) => <li key={i}>{m}</li>)}
                      </ul>
                    </section>
                    <section className="rounded-lg border border-slate-200 p-3.5">
                      <h4 className="text-xs font-semibold uppercase tracking-wide text-slate-500 mb-2">
                        7. Suggested Next Research Steps
                      </h4>
                      <ul className="list-disc pl-4 space-y-1 text-xs text-slate-700">
                        {activeReport.suggested_next_steps.map((s, i) => <li key={i}>{s}</li>)}
                      </ul>
                    </section>
                  </div>
                </div>
              )}

              <div className="pt-3 border-t border-slate-100 text-[11px] text-slate-500 italic">
                {activeReport.disclaimer}
              </div>
            </div>
          )}
        </div>
      </div>

      <ConfirmModal
        open={Boolean(deleteTarget)}
        title="Delete research report?"
        description="This saved report will be permanently removed from the database."
        onConfirm={handleDeleteReport}
        onCancel={() => setDeleteTarget(null)}
      />
    </div>
  );
};
