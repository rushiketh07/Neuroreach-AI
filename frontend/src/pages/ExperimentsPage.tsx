import React, { useEffect, useState } from 'react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { FlaskConical, Plus, Sparkles, Trash2, X } from 'lucide-react';
import { api } from '../api';
import type { Experiment, ExperimentResult } from '../types';
import { Badge } from '../components/Badge';
import { ConfirmModal } from '../components/ConfirmModal';
import { EmptyState, ErrorBanner } from '../components/EmptyState';

interface ExperimentsPageProps {
  onDataChanged: () => void;
}

export const ExperimentsPage: React.FC<ExperimentsPageProps> = ({ onDataChanged }) => {
  const [experiments, setExperiments] = useState<Experiment[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);

  const [createOpen, setCreateOpen] = useState(false);
  const [form, setForm] = useState({
    name: '',
    hypothesis: '',
    target_audience: '',
    channel: 'Email',
    status: 'Planned',
    start_date: '',
    end_date: '',
    is_demo: false,
    variant_a_desc: 'Technology-focused message emphasizing device capabilities.',
    variant_b_desc: 'Clinical workflow-focused message emphasizing evaluation priorities.',
  });

  const [resultModalExpId, setResultModalExpId] = useState<number | null>(null);
  const [editingResultId, setEditingResultId] = useState<number | null>(null);
  const [resultForm, setResultForm] = useState({
    variant_label: 'Variant A',
    variant_description: '',
    messages_sent: 0,
    responses: 0,
    positive_responses: 0,
    meetings_scheduled: 0,
    notes: '',
  });

  const [analyzingId, setAnalyzingId] = useState<number | null>(null);
  const [deleteTarget, setDeleteTarget] = useState<Experiment | null>(null);

  const loadExperiments = async () => {
    setLoading(true);
    try {
      const list = await api.listExperiments();
      setExperiments(list);
    } catch (err: any) {
      setError(err.message || 'Failed to load experiments');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadExperiments();
  }, []);

  const handleCreateExperiment = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    try {
      await api.createExperiment({
        name: form.name,
        hypothesis: form.hypothesis,
        target_audience: form.target_audience,
        channel: form.channel,
        status: form.status,
        start_date: form.start_date || null,
        end_date: form.end_date || null,
        is_demo: form.is_demo,
        variants: [
          {
            variant_label: 'Variant A',
            variant_description: form.variant_a_desc,
            messages_sent: 0,
            responses: 0,
            positive_responses: 0,
            meetings_scheduled: 0,
            is_demo: form.is_demo,
          },
          {
            variant_label: 'Variant B',
            variant_description: form.variant_b_desc,
            messages_sent: 0,
            responses: 0,
            positive_responses: 0,
            meetings_scheduled: 0,
            is_demo: form.is_demo,
          },
        ],
      });
      setCreateOpen(false);
      setForm({ ...form, name: '', hypothesis: '', target_audience: '' });
      setNotice('Created new GTM experiment.');
      await loadExperiments();
      onDataChanged();
    } catch (err: any) {
      setError(err.message || 'Failed to create experiment');
    }
  };

  const openEditResult = (expId: number, r: ExperimentResult) => {
    setResultModalExpId(expId);
    setEditingResultId(r.id);
    setResultForm({
      variant_label: r.variant_label,
      variant_description: r.variant_description,
      messages_sent: r.messages_sent,
      responses: r.responses,
      positive_responses: r.positive_responses,
      meetings_scheduled: r.meetings_scheduled,
      notes: r.notes || '',
    });
  };

  const openAddResult = (expId: number) => {
    setResultModalExpId(expId);
    setEditingResultId(null);
    setResultForm({
      variant_label: 'Variant C',
      variant_description: '',
      messages_sent: 0,
      responses: 0,
      positive_responses: 0,
      meetings_scheduled: 0,
      notes: '',
    });
  };

  const handleSaveResult = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!resultModalExpId) return;
    setError(null);
    try {
      if (editingResultId) {
        await api.updateExperimentResult(editingResultId, resultForm);
        setNotice('Updated variant outcomes and recalculated rates.');
      } else {
        await api.addExperimentResult(resultModalExpId, resultForm);
        setNotice('Added variant outcome record.');
      }
      setResultModalExpId(null);
      await loadExperiments();
      onDataChanged();
    } catch (err: any) {
      setError(err.message || 'Validation error — check counts (responses ≤ sent, positive ≤ responses).');
    }
  };

  const handleAnalyze = async (expId: number) => {
    setAnalyzingId(expId);
    setError(null);
    try {
      await api.analyzeExperiment(expId);
      await loadExperiments();
    } catch (err: any) {
      setError(err.message || 'Failed to analyze experiment');
    } finally {
      setAnalyzingId(null);
    }
  };

  const handleDeleteExp = async () => {
    if (!deleteTarget) return;
    try {
      await api.deleteExperiment(deleteTarget.id);
      setDeleteTarget(null);
      await loadExperiments();
      onDataChanged();
    } catch (err: any) {
      setError(err.message || 'Failed to delete experiment');
    }
  };

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="text-lg font-semibold text-slate-900">GTM Experiment Tracker</h2>
          <p className="text-xs text-slate-500">
            Test outreach hypotheses with automatic Response Rate, Positive Response Rate, and Meeting Conversion Rate math.
          </p>
        </div>
        <button className="btn-primary" onClick={() => setCreateOpen(true)}>
          <Plus className="h-4 w-4" /> New Experiment
        </button>
      </div>

      {error && <ErrorBanner message={error} onDismiss={() => setError(null)} />}
      {notice && (
        <div className="rounded-lg border border-emerald-200 bg-emerald-50 px-3.5 py-2 text-xs font-medium text-emerald-800 flex items-center justify-between">
          <span>{notice}</span>
          <button onClick={() => setNotice(null)} className="underline">Dismiss</button>
        </div>
      )}

      {!loading && experiments.length === 0 ? (
        <EmptyState
          title="No experiments created yet"
          description="Create an A/B outreach experiment to compare messaging variants and track real conversion rates."
          action={
            <button className="btn-primary" onClick={() => setCreateOpen(true)}>
              <Plus className="h-4 w-4" /> Create Experiment
            </button>
          }
        />
      ) : (
        <div className="space-y-6">
          {experiments.map((exp) => {
            const chartData = exp.results.map((r) => ({
              name: r.variant_label,
              'Response Rate (%)': r.response_rate,
              'Positive Rate (%)': r.positive_response_rate,
              'Meeting Rate (%)': r.meeting_conversion_rate,
            }));

            return (
              <div key={exp.id} className="card p-5 space-y-5">
                <div className="flex flex-wrap items-start justify-between gap-3 border-b border-slate-100 pb-4">
                  <div className="space-y-1">
                    <div className="flex flex-wrap items-center gap-2">
                      <FlaskConical className="h-4 w-4 text-brand-600" />
                      <h3 className="text-base font-semibold text-slate-900">{exp.name}</h3>
                      <Badge tone={exp.status === 'Active' ? 'emerald' : exp.status === 'Completed' ? 'blue' : 'slate'}>
                        {exp.status}
                      </Badge>
                      {exp.is_demo && <Badge tone="amber">SIMULATED DEMO DATA</Badge>}
                    </div>
                    <p className="text-xs text-slate-700">
                      <span className="font-semibold">Hypothesis:</span> {exp.hypothesis}
                    </p>
                    <p className="text-[11px] text-slate-500">
                      Target: {exp.target_audience} · Channel: {exp.channel} ·{' '}
                      {exp.start_date || 'TBD'} → {exp.end_date || 'TBD'}
                    </p>
                  </div>
                  <div className="flex flex-wrap items-center gap-2">
                    <button className="btn-secondary text-xs py-1.5" onClick={() => openAddResult(exp.id)}>
                      <Plus className="h-3.5 w-3.5" /> Add Variant
                    </button>
                    <button
                      className="btn-accent text-xs py-1.5"
                      onClick={() => handleAnalyze(exp.id)}
                      disabled={analyzingId === exp.id}
                    >
                      <Sparkles className="h-3.5 w-3.5" />
                      {analyzingId === exp.id ? 'Analyzing...' : 'Analyze Experiment'}
                    </button>
                    <button className="btn-danger py-1.5" onClick={() => setDeleteTarget(exp)}>
                      <Trash2 className="h-3.5 w-3.5" />
                    </button>
                  </div>
                </div>

                {/* Variants Table + Chart */}
                <div className="grid grid-cols-1 xl:grid-cols-5 gap-5">
                  <div className="xl:col-span-3 overflow-x-auto">
                    <table className="w-full text-left border-collapse text-xs">
                      <thead>
                        <tr className="border-b border-slate-200 bg-slate-50 text-[10px] font-semibold uppercase tracking-wide text-slate-500">
                          <th className="px-3 py-2">Variant</th>
                          <th className="px-2 py-2 text-right">Sent</th>
                          <th className="px-2 py-2 text-right">Resp</th>
                          <th className="px-2 py-2 text-right">Pos</th>
                          <th className="px-2 py-2 text-right">Mtgs</th>
                          <th className="px-2 py-2 text-right">Resp %</th>
                          <th className="px-2 py-2 text-right">Pos %</th>
                          <th className="px-2 py-2 text-right">Mtg %</th>
                          <th className="px-2 py-2 text-right">Edit</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-slate-100">
                        {exp.results.map((r) => (
                          <tr key={r.id} className="hover:bg-slate-50">
                            <td className="px-3 py-2.5 max-w-[190px]">
                              <div className="font-semibold text-slate-900">{r.variant_label}</div>
                              <div className="text-[11px] text-slate-500 line-clamp-2">{r.variant_description}</div>
                            </td>
                            <td className="px-2 py-2.5 text-right font-mono">{r.messages_sent}</td>
                            <td className="px-2 py-2.5 text-right font-mono">{r.responses}</td>
                            <td className="px-2 py-2.5 text-right font-mono">{r.positive_responses}</td>
                            <td className="px-2 py-2.5 text-right font-mono">{r.meetings_scheduled}</td>
                            <td className="px-2 py-2.5 text-right font-semibold text-brand-700">{r.response_rate}%</td>
                            <td className="px-2 py-2.5 text-right font-semibold text-emerald-700">{r.positive_response_rate}%</td>
                            <td className="px-2 py-2.5 text-right font-semibold text-indigo-700">{r.meeting_conversion_rate}%</td>
                            <td className="px-2 py-2.5 text-right">
                              <button
                                onClick={() => openEditResult(exp.id, r)}
                                className="text-brand-600 hover:underline font-medium"
                              >
                                Record
                              </button>
                            </td>
                          </tr>
                        ))}
                        <tr className="bg-slate-50 font-semibold text-slate-800">
                          <td className="px-3 py-2">Total / Overall</td>
                          <td className="px-2 py-2 text-right font-mono">{exp.totals.messages_sent}</td>
                          <td className="px-2 py-2 text-right font-mono">{exp.totals.responses}</td>
                          <td className="px-2 py-2 text-right font-mono">{exp.totals.positive_responses}</td>
                          <td className="px-2 py-2 text-right font-mono">{exp.totals.meetings_scheduled}</td>
                          <td className="px-2 py-2 text-right">{exp.totals.response_rate}%</td>
                          <td className="px-2 py-2 text-right">{exp.totals.positive_response_rate}%</td>
                          <td className="px-2 py-2 text-right">{exp.totals.meeting_conversion_rate}%</td>
                          <td />
                        </tr>
                      </tbody>
                    </table>
                  </div>

                  <div className="xl:col-span-2 h-56">
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart data={chartData} margin={{ top: 8, right: 8, left: -12, bottom: 0 }}>
                        <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" vertical={false} />
                        <XAxis dataKey="name" tick={{ fontSize: 11, fill: '#475569' }} />
                        <YAxis unit="%" tick={{ fontSize: 11, fill: '#64748b' }} />
                        <Tooltip contentStyle={{ fontSize: 11, borderRadius: 8 }} />
                        <Legend wrapperStyle={{ fontSize: 11 }} />
                        <Bar dataKey="Response Rate (%)" fill="#1d6ce0" radius={[3, 3, 0, 0]} />
                        <Bar dataKey="Positive Rate (%)" fill="#10b981" radius={[3, 3, 0, 0]} />
                        <Bar dataKey="Meeting Rate (%)" fill="#4f46e5" radius={[3, 3, 0, 0]} />
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                </div>

                {/* AI Analysis Block */}
                {exp.ai_analysis && (
                  <div className="rounded-xl border border-slate-200 bg-slate-50 p-4 space-y-2.5 text-xs">
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <span className="font-semibold text-slate-900">Experiment Analysis</span>
                      <Badge tone={exp.ai_analysis.is_ai_generated ? 'emerald' : 'slate'}>
                        {exp.ai_analysis.is_ai_generated
                          ? `Gemini (${exp.ai_analysis.model_used})`
                          : 'Deterministic Analysis'}
                      </Badge>
                    </div>
                    <p className="text-slate-800">
                      <span className="font-semibold">Observed Leader:</span> {exp.ai_analysis.observed_winner}
                    </p>
                    <p className="text-slate-700">{exp.ai_analysis.summary}</p>
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-3 pt-1">
                      <div>
                        <div className="font-semibold text-slate-700 mb-1">Possible Reasons</div>
                        <ul className="list-disc pl-4 space-y-0.5 text-slate-600">
                          {(exp.ai_analysis.possible_reasons || []).map((x, i) => <li key={i}>{x}</li>)}
                        </ul>
                      </div>
                      <div>
                        <div className="font-semibold text-amber-800 mb-1">Limitations</div>
                        <ul className="list-disc pl-4 space-y-0.5 text-slate-600">
                          {(exp.ai_analysis.limitations || []).map((x, i) => <li key={i}>{x}</li>)}
                        </ul>
                      </div>
                    </div>
                    <p className="text-slate-700 pt-1">
                      <span className="font-semibold">Recommended Next Experiment:</span>{' '}
                      {exp.ai_analysis.recommended_next_experiment}
                    </p>
                  </div>
                )}
              </div>
            );
          })}
        </div>
      )}

      {/* Create Experiment Modal */}
      {createOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/40 p-4">
          <div className="card w-full max-w-xl max-h-[90vh] overflow-y-auto p-6 shadow-xl">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-base font-semibold text-slate-900">Create GTM Experiment</h3>
              <button onClick={() => setCreateOpen(false)} className="text-slate-400 hover:text-slate-600">
                <X className="h-4 w-4" />
              </button>
            </div>
            <form onSubmit={handleCreateExperiment} className="space-y-3">
              <div>
                <label className="label">Experiment Name *</label>
                <input className="input" required value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} />
              </div>
              <div>
                <label className="label">Hypothesis *</label>
                <textarea className="input min-h-[65px]" required value={form.hypothesis} onChange={(e) => setForm({ ...form, hypothesis: e.target.value })} />
              </div>
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="label">Target Audience *</label>
                  <input className="input" required value={form.target_audience} onChange={(e) => setForm({ ...form, target_audience: e.target.value })} placeholder="e.g., Psychiatry clinics" />
                </div>
                <div>
                  <label className="label">Communication Channel *</label>
                  <input className="input" required value={form.channel} onChange={(e) => setForm({ ...form, channel: e.target.value })} placeholder="Email / WhatsApp / LinkedIn" />
                </div>
                <div>
                  <label className="label">Start Date</label>
                  <input type="date" className="input" value={form.start_date} onChange={(e) => setForm({ ...form, start_date: e.target.value })} />
                </div>
                <div>
                  <label className="label">End Date</label>
                  <input type="date" className="input" value={form.end_date} onChange={(e) => setForm({ ...form, end_date: e.target.value })} />
                </div>
              </div>
              <div>
                <label className="label">Variant A Description</label>
                <input className="input" value={form.variant_a_desc} onChange={(e) => setForm({ ...form, variant_a_desc: e.target.value })} />
              </div>
              <div>
                <label className="label">Variant B Description</label>
                <input className="input" value={form.variant_b_desc} onChange={(e) => setForm({ ...form, variant_b_desc: e.target.value })} />
              </div>
              <label className="inline-flex items-center gap-2 text-xs text-slate-600 pt-1">
                <input type="checkbox" checked={form.is_demo} onChange={(e) => setForm({ ...form, is_demo: e.target.checked })} />
                Label as simulated / demo data
              </label>
              <div className="flex justify-end gap-2 pt-3 border-t border-slate-100">
                <button type="button" className="btn-secondary" onClick={() => setCreateOpen(false)}>Cancel</button>
                <button type="submit" className="btn-primary">Create Experiment</button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Record / Edit Variant Outcomes Modal */}
      {resultModalExpId !== null && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/40 p-4">
          <div className="card w-full max-w-md p-6 shadow-xl">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-base font-semibold text-slate-900">
                {editingResultId ? 'Record Variant Outcomes' : 'Add Message Variant'}
              </h3>
              <button onClick={() => setResultModalExpId(null)} className="text-slate-400 hover:text-slate-600">
                <X className="h-4 w-4" />
              </button>
            </div>
            <form onSubmit={handleSaveResult} className="space-y-3">
              <div>
                <label className="label">Variant Label *</label>
                <input className="input" required value={resultForm.variant_label} onChange={(e) => setResultForm({ ...resultForm, variant_label: e.target.value })} />
              </div>
              <div>
                <label className="label">Variant Description *</label>
                <textarea className="input min-h-[60px]" required value={resultForm.variant_description} onChange={(e) => setResultForm({ ...resultForm, variant_description: e.target.value })} />
              </div>
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="label">Contacts Approached / Sent</label>
                  <input type="number" min={0} className="input" value={resultForm.messages_sent} onChange={(e) => setResultForm({ ...resultForm, messages_sent: Number(e.target.value) })} />
                </div>
                <div>
                  <label className="label">Total Responses</label>
                  <input type="number" min={0} className="input" value={resultForm.responses} onChange={(e) => setResultForm({ ...resultForm, responses: Number(e.target.value) })} />
                </div>
                <div>
                  <label className="label">Positive Responses</label>
                  <input type="number" min={0} className="input" value={resultForm.positive_responses} onChange={(e) => setResultForm({ ...resultForm, positive_responses: Number(e.target.value) })} />
                </div>
                <div>
                  <label className="label">Meetings Scheduled</label>
                  <input type="number" min={0} className="input" value={resultForm.meetings_scheduled} onChange={(e) => setResultForm({ ...resultForm, meetings_scheduled: Number(e.target.value) })} />
                </div>
              </div>
              <div>
                <label className="label">Notes</label>
                <input className="input" value={resultForm.notes} onChange={(e) => setResultForm({ ...resultForm, notes: e.target.value })} placeholder="Context or date range..." />
              </div>
              <div className="flex justify-end gap-2 pt-3 border-t border-slate-100">
                <button type="button" className="btn-secondary" onClick={() => setResultModalExpId(null)}>Cancel</button>
                <button type="submit" className="btn-primary">Save Outcomes</button>
              </div>
            </form>
          </div>
        </div>
      )}

      <ConfirmModal
        open={Boolean(deleteTarget)}
        title="Delete experiment?"
        description={`Remove "${deleteTarget?.name}" and all recorded variant outcomes?`}
        onConfirm={handleDeleteExp}
        onCancel={() => setDeleteTarget(null)}
      />
    </div>
  );
};
