import React, { useEffect, useState } from 'react';
import {
  AlertCircle,
  Edit3,
  Plus,
  Sparkles,
  Trash2,
  X,
} from 'lucide-react';
import { api } from '../api';
import type { Doctor, Lead, LeadStatus, Provider, ScoringConfig, ScoringInputs } from '../types';
import { Badge, leadStageTone, priorityTone } from '../components/Badge';
import { ConfirmModal } from '../components/ConfirmModal';
import { EmptyState, ErrorBanner } from '../components/EmptyState';

interface LeadManagementPageProps {
  onDataChanged: () => void;
}

export const LeadManagementPage: React.FC<LeadManagementPageProps> = ({ onDataChanged }) => {
  const [leads, setLeads] = useState<Lead[]>([]);
  const [providers, setProviders] = useState<Provider[]>([]);
  const [doctors, setDoctors] = useState<Doctor[]>([]);
  const [scoringConfig, setScoringConfig] = useState<ScoringConfig | null>(null);

  const [statusFilter, setStatusFilter] = useState('All');
  const [priorityFilter, setPriorityFilter] = useState('All');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);

  const [createOpen, setCreateOpen] = useState(false);
  const [newProviderId, setNewProviderId] = useState<number | ''>('');
  const [newDoctorId, setNewDoctorId] = useState<number | ''>('');
  const [newNotes, setNewNotes] = useState('');

  const [selectedLead, setSelectedLead] = useState<Lead | null>(null);
  const [editStatus, setEditStatus] = useState<LeadStatus>('New');
  const [editDoctorId, setEditDoctorId] = useState<number | ''>('');
  const [editNotes, setEditNotes] = useState('');
  const [editLastContact, setEditLastContact] = useState('');
  const [editNextFollowUp, setEditNextFollowUp] = useState('');
  const [editInputs, setEditInputs] = useState<ScoringInputs | null>(null);
  const [saving, setSaving] = useState(false);
  const [explaining, setExplaining] = useState(false);

  const [deleteTarget, setDeleteTarget] = useState<Lead | null>(null);

  const loadAll = async () => {
    setLoading(true);
    setError(null);
    try {
      const [lList, pList, dList, cfg] = await Promise.all([
        api.listLeads({ status: statusFilter, priority: priorityFilter }),
        api.listProviders(),
        api.listDoctors(),
        api.getScoringConfig(),
      ]);
      setLeads(lList);
      setProviders(pList);
      setDoctors(dList);
      setScoringConfig(cfg);
      if (!newProviderId && pList.length > 0) setNewProviderId(pList[0].id);
    } catch (err: any) {
      setError(err.message || 'Failed to load leads');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadAll();
  }, [statusFilter, priorityFilter]);

  const openDetail = (lead: Lead) => {
    setSelectedLead(lead);
    setEditStatus(lead.lead_status);
    setEditDoctorId(lead.doctor_id || '');
    setEditNotes(lead.assigned_notes || '');
    setEditLastContact(lead.last_contact_date || '');
    setEditNextFollowUp(lead.next_follow_up_date || '');
    setEditInputs({ ...lead.scoring_inputs });
  };

  const handleCreateLead = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newProviderId) return;
    setSaving(true);
    setError(null);
    try {
      const created = await api.createLead({
        provider_id: Number(newProviderId),
        doctor_id: newDoctorId ? Number(newDoctorId) : null,
        lead_status: 'New',
        assigned_notes: newNotes,
      });
      setCreateOpen(false);
      setNewNotes('');
      setNewDoctorId('');
      setNotice(`Created Lead #${created.id} for ${created.provider_name} (Score: ${created.priority_score}/100).`);
      await loadAll();
      onDataChanged();
    } catch (err: any) {
      setError(err.message || 'Failed to create lead');
    } finally {
      setSaving(false);
    }
  };

  const handleQuickStatus = async (leadId: number, status: LeadStatus) => {
    try {
      await api.updateLead(leadId, { lead_status: status });
      await loadAll();
      onDataChanged();
    } catch (err: any) {
      setError(err.message || 'Failed to update lead status');
    }
  };

  const handleSaveDetail = async () => {
    if (!selectedLead || !editInputs) return;
    setSaving(true);
    setError(null);
    try {
      const updated = await api.updateLead(selectedLead.id, {
        lead_status: editStatus,
        doctor_id: editDoctorId ? Number(editDoctorId) : null,
        assigned_notes: editNotes,
        last_contact_date: editLastContact || null,
        next_follow_up_date: editNextFollowUp || null,
        scoring_inputs: editInputs,
      });
      setSelectedLead(updated);
      setNotice(`Updated Lead #${updated.id}. Recalculated Python score: ${updated.priority_score}/100.`);
      await loadAll();
      onDataChanged();
    } catch (err: any) {
      setError(err.message || 'Failed to save lead updates');
    } finally {
      setSaving(false);
    }
  };

  const handleExplain = async () => {
    if (!selectedLead) return;
    setExplaining(true);
    setError(null);
    try {
      const updated = await api.explainLead(selectedLead.id);
      setSelectedLead(updated);
      await loadAll();
    } catch (err: any) {
      setError(err.message || 'Failed to generate score explanation');
    } finally {
      setExplaining(false);
    }
  };

  const handleDelete = async () => {
    if (!deleteTarget) return;
    try {
      await api.deleteLead(deleteTarget.id);
      if (selectedLead?.id === deleteTarget.id) setSelectedLead(null);
      setDeleteTarget(null);
      await loadAll();
      onDataChanged();
    } catch (err: any) {
      setError(err.message || 'Failed to delete lead');
    }
  };

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="text-lg font-semibold text-slate-900">Lead Management &amp; Prioritization</h2>
          <p className="text-xs text-slate-500">
            Transparent rule-based scoring in Python (0–100). Missing fields are marked Unknown and never penalized as negative evidence.
          </p>
        </div>
        <button className="btn-primary" onClick={() => setCreateOpen(true)}>
          <Plus className="h-4 w-4" /> Convert Provider to Lead
        </button>
      </div>

      <div className="rounded-lg border border-blue-200 bg-blue-50/70 px-3.5 py-2.5 text-xs text-blue-900 flex items-start gap-2">
        <AlertCircle className="h-4 w-4 shrink-0 mt-0.5 text-blue-600" />
        <span>
          <strong>Disclaimer:</strong> Experimental business prioritization framework only — NOT a clinical suitability assessment. Gemini may generate a narrative explanation, but numerical scores are strictly calculated by deterministic Python rules.
        </span>
      </div>

      {error && <ErrorBanner message={error} onDismiss={() => setError(null)} />}
      {notice && (
        <div className="rounded-lg border border-emerald-200 bg-emerald-50 px-3.5 py-2 text-xs font-medium text-emerald-800 flex items-center justify-between">
          <span>{notice}</span>
          <button onClick={() => setNotice(null)} className="underline">Dismiss</button>
        </div>
      )}

      {/* Filters */}
      <div className="card p-4 flex flex-wrap gap-3 items-center">
        <select className="input w-auto min-w-[180px]" value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)}>
          <option value="All">All Lead Stages</option>
          {(scoringConfig?.stages || []).map((st) => (
            <option key={st} value={st}>{st}</option>
          ))}
        </select>
        <select className="input w-auto min-w-[170px]" value={priorityFilter} onChange={(e) => setPriorityFilter(e.target.value)}>
          <option value="All">All Priority Tiers</option>
          <option value="High Priority">High Priority (≥ 70)</option>
          <option value="Medium Priority">Medium Priority (45–69)</option>
          <option value="Low Priority">Low Priority (&lt; 45)</option>
        </select>
        <span className="text-xs text-slate-500 ml-auto">{leads.length} lead(s)</span>
      </div>

      {/* Leads Table */}
      <div className="card overflow-hidden">
        {!loading && leads.length === 0 ? (
          <div className="p-6">
            <EmptyState
              title="No leads found"
              description="Convert a healthcare provider from Market Mapping or click the button above to create your first lead."
              action={
                <button className="btn-primary" onClick={() => setCreateOpen(true)}>
                  <Plus className="h-4 w-4" /> Create Lead
                </button>
              }
            />
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse text-sm">
              <thead>
                <tr className="border-b border-slate-200 bg-slate-50/70 text-[11px] font-semibold uppercase tracking-wide text-slate-500">
                  <th className="px-4 py-3">Lead</th>
                  <th className="px-4 py-3">Score</th>
                  <th className="px-4 py-3">Status</th>
                  <th className="px-4 py-3">Contact / Decision Maker</th>
                  <th className="px-4 py-3">Follow-Up</th>
                  <th className="px-4 py-3">Missing Data</th>
                  <th className="px-4 py-3 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {leads.map((l) => (
                  <tr key={l.id} className="hover:bg-slate-50/70">
                    <td className="px-4 py-3 min-w-[200px]">
                      <div className="flex items-center gap-1.5">
                        <span className="text-[11px] text-slate-400 font-mono">#{l.id}</span>
                        <span className="font-medium text-slate-900">{l.provider_name}</span>
                      </div>
                      <div className="text-[11px] text-slate-500 mt-0.5">
                        {l.provider_city} · {l.provider_type}
                      </div>
                    </td>
                    <td className="px-4 py-3 whitespace-nowrap">
                      <div className="flex items-center gap-2">
                        <span className="text-sm font-semibold text-slate-900">{Math.round(l.priority_score)}/100</span>
                        <Badge tone={priorityTone(l.priority_category)}>{l.priority_category}</Badge>
                      </div>
                    </td>
                    <td className="px-4 py-3 whitespace-nowrap">
                      <select
                        className="rounded-md border border-slate-200 bg-white px-2 py-1 text-xs font-medium text-slate-700"
                        value={l.lead_status}
                        onChange={(e) => handleQuickStatus(l.id, e.target.value as LeadStatus)}
                      >
                        {(scoringConfig?.stages || []).map((st) => (
                          <option key={st} value={st}>{st}</option>
                        ))}
                      </select>
                    </td>
                    <td className="px-4 py-3 text-xs text-slate-700">
                      {l.doctor_name ? (
                        <div>
                          <div className="font-medium">{l.doctor_name}</div>
                          <div className="text-[11px] text-slate-500">{l.doctor_role}</div>
                        </div>
                      ) : (
                        <span className="text-slate-400 italic">Not yet verified</span>
                      )}
                    </td>
                    <td className="px-4 py-3 whitespace-nowrap text-xs text-slate-600">
                      <div>Next: {l.next_follow_up_date || '—'}</div>
                      <div className="text-[11px] text-slate-400">Last: {l.last_contact_date || '—'}</div>
                    </td>
                    <td className="px-4 py-3 whitespace-nowrap">
                      {l.missing_info.length > 0 ? (
                        <Badge tone="amber">{l.missing_info.length} unknown</Badge>
                      ) : (
                        <Badge tone="emerald">Complete</Badge>
                      )}
                    </td>
                    <td className="px-4 py-3 whitespace-nowrap text-right">
                      <div className="inline-flex items-center gap-1">
                        <button
                          onClick={() => openDetail(l)}
                          className="rounded p-1.5 text-slate-600 hover:bg-slate-100"
                          title="Score & Edit Lead"
                        >
                          <Edit3 className="h-4 w-4" />
                        </button>
                        <button
                          onClick={() => setDeleteTarget(l)}
                          className="rounded p-1.5 text-rose-500 hover:bg-rose-50"
                          title="Delete Lead"
                        >
                          <Trash2 className="h-4 w-4" />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Create Lead Modal */}
      {createOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/40 p-4">
          <div className="card w-full max-w-md p-6 shadow-xl">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-base font-semibold text-slate-900">Convert Provider to Lead</h3>
              <button onClick={() => setCreateOpen(false)} className="text-slate-400 hover:text-slate-600">
                <X className="h-4 w-4" />
              </button>
            </div>
            <form onSubmit={handleCreateLead} className="space-y-4">
              <div>
                <label className="label">Provider *</label>
                <select
                  className="input"
                  value={newProviderId}
                  onChange={(e) => setNewProviderId(Number(e.target.value))}
                >
                  {providers.map((p) => (
                    <option key={p.id} value={p.id}>
                      {p.provider_name} ({p.city})
                    </option>
                  ))}
                </select>
              </div>
              <div>
                <label className="label">Associated Doctor / Decision Maker (optional)</label>
                <select
                  className="input"
                  value={newDoctorId}
                  onChange={(e) => setNewDoctorId(e.target.value ? Number(e.target.value) : '')}
                >
                  <option value="">None / Not yet verified</option>
                  {doctors.map((d) => (
                    <option key={d.id} value={d.id}>
                      {d.full_name} ({d.specialty})
                    </option>
                  ))}
                </select>
              </div>
              <div>
                <label className="label">Initial Notes</label>
                <textarea
                  className="input min-h-[75px]"
                  value={newNotes}
                  onChange={(e) => setNewNotes(e.target.value)}
                  placeholder="Initial qualification context..."
                />
              </div>
              <p className="text-[11px] text-slate-500">
                Initial score is conservatively inferred by Python from verified provider fields, leaving uncertain criteria as Unknown.
              </p>
              <div className="flex justify-end gap-2">
                <button type="button" className="btn-secondary" onClick={() => setCreateOpen(false)}>Cancel</button>
                <button type="submit" className="btn-primary" disabled={saving}>
                  {saving ? 'Creating...' : 'Create Lead'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Score Calculator & Lead Detail Drawer */}
      {selectedLead && editInputs && scoringConfig && (
        <div className="fixed inset-0 z-50 flex justify-end bg-slate-900/30">
          <div className="w-full max-w-2xl bg-white h-full shadow-2xl border-l border-slate-200 overflow-y-auto p-6 space-y-5">
            <div className="flex items-start justify-between gap-3 border-b border-slate-100 pb-4">
              <div>
                <div className="flex items-center gap-2">
                  <span className="text-xs font-mono text-slate-400">Lead #{selectedLead.id}</span>
                  <Badge tone={priorityTone(selectedLead.priority_category)}>
                    {Math.round(selectedLead.priority_score)}/100 · {selectedLead.priority_category}
                  </Badge>
                  <Badge tone={leadStageTone(selectedLead.lead_status)}>{selectedLead.lead_status}</Badge>
                </div>
                <h3 className="mt-1 text-lg font-semibold text-slate-900">{selectedLead.provider_name}</h3>
                <p className="text-xs text-slate-500">{selectedLead.provider_city} · {selectedLead.provider_specializations}</p>
              </div>
              <button onClick={() => setSelectedLead(null)} className="text-slate-400 hover:text-slate-600">
                <X className="h-5 w-5" />
              </button>
            </div>

            {/* Score Explanation Box */}
            <div className="rounded-xl border border-slate-200 bg-slate-50 p-4 space-y-2.5">
              <div className="flex items-center justify-between">
                <h4 className="text-xs font-semibold uppercase tracking-wide text-slate-600">Python Score Explanation</h4>
                <button className="btn-secondary text-xs py-1 px-2.5" onClick={handleExplain} disabled={explaining}>
                  <Sparkles className="h-3.5 w-3.5" /> {explaining ? 'Explaining...' : 'Generate AI Explanation'}
                </button>
              </div>
              <p className="text-xs text-slate-700 leading-relaxed">{selectedLead.score_explanation}</p>
              {selectedLead.ai_explanation && (
                <div className="mt-2 rounded-lg bg-white border border-slate-200 p-3 text-xs text-slate-700 leading-relaxed">
                  {selectedLead.ai_explanation}
                </div>
              )}
            </div>

            {/* Missing Information */}
            {selectedLead.missing_info.length > 0 && (
              <div className="rounded-xl border border-amber-200 bg-amber-50/70 p-3.5">
                <h4 className="text-xs font-semibold text-amber-900 mb-1">Missing Information (Not Penalized as Negative Evidence)</h4>
                <ul className="list-disc pl-4 text-xs text-amber-800 space-y-0.5">
                  {selectedLead.missing_info.map((m, i) => <li key={i}>{m}</li>)}
                </ul>
              </div>
            )}

            {/* CRM Fields */}
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <div>
                <label className="label">Lead Status</label>
                <select className="input" value={editStatus} onChange={(e) => setEditStatus(e.target.value as LeadStatus)}>
                  {scoringConfig.stages.map((st) => (
                    <option key={st} value={st}>{st}</option>
                  ))}
                </select>
              </div>
              <div>
                <label className="label">Associated Doctor / Decision Maker</label>
                <select
                  className="input"
                  value={editDoctorId}
                  onChange={(e) => setEditDoctorId(e.target.value ? Number(e.target.value) : '')}
                >
                  <option value="">None / Unverified</option>
                  {doctors.map((d) => (
                    <option key={d.id} value={d.id}>{d.full_name}</option>
                  ))}
                </select>
              </div>
              <div>
                <label className="label">Last Contact Date</label>
                <input type="date" className="input" value={editLastContact} onChange={(e) => setEditLastContact(e.target.value)} />
              </div>
              <div>
                <label className="label">Next Follow-Up Date</label>
                <input type="date" className="input" value={editNextFollowUp} onChange={(e) => setEditNextFollowUp(e.target.value)} />
              </div>
              <div className="sm:col-span-2">
                <label className="label">Assigned Notes</label>
                <textarea className="input min-h-[70px]" value={editNotes} onChange={(e) => setEditNotes(e.target.value)} />
              </div>
            </div>

            {/* Adjustable Scoring Inputs */}
            <div className="space-y-3 border-t border-slate-100 pt-4">
              <h4 className="text-sm font-semibold text-slate-900">Transparent Rule-Based Scoring Criteria (Max 100)</h4>
              <div className="grid grid-cols-1 gap-3">
                {(Object.keys(scoringConfig.criteria) as (keyof ScoringInputs)[]).map((key) => {
                  const cfg = scoringConfig.criteria[key];
                  const breakdownItem = selectedLead.score_breakdown[key];
                  return (
                    <div key={key} className="rounded-lg border border-slate-200 p-3">
                      <div className="flex items-center justify-between mb-1.5">
                        <span className="text-xs font-semibold text-slate-800">{cfg.label}</span>
                        <span className="text-xs font-medium text-slate-500">
                          {breakdownItem?.assessed
                            ? `${breakdownItem.points_awarded} / ${cfg.max_points} pts`
                            : `Unknown (0 / ${cfg.max_points} pts)`}
                        </span>
                      </div>
                      <select
                        className="input text-xs"
                        value={editInputs[key]}
                        onChange={(e) => setEditInputs({ ...editInputs, [key]: e.target.value as any })}
                      >
                        {cfg.options.map((opt) => (
                          <option key={opt.value} value={opt.value}>
                            {opt.points === null ? '[Unknown]' : `[${opt.points} pts]`} — {opt.description}
                          </option>
                        ))}
                      </select>
                    </div>
                  );
                })}
              </div>
            </div>

            <div className="flex justify-end gap-2 pt-3 border-t border-slate-200 sticky bottom-0 bg-white pb-2">
              <button className="btn-secondary" onClick={() => setSelectedLead(null)}>Close</button>
              <button className="btn-primary" onClick={handleSaveDetail} disabled={saving}>
                {saving ? 'Recalculating & Saving...' : 'Save & Recalculate Score'}
              </button>
            </div>
          </div>
        </div>
      )}

      <ConfirmModal
        open={Boolean(deleteTarget)}
        title="Delete lead record?"
        description={`Remove Lead #${deleteTarget?.id} (${deleteTarget?.provider_name}) from the CRM pipeline?`}
        onConfirm={handleDelete}
        onCancel={() => setDeleteTarget(null)}
      />
    </div>
  );
};
