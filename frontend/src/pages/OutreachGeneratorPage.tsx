import React, { useEffect, useState } from 'react';
import {
  Check,
  Copy,
  RefreshCw,
  Save,
  ShieldCheck,
  Sparkles,
  Trash2,
} from 'lucide-react';
import { api } from '../api';
import type { OutreachChannel, OutreachRecord, OutreachStatus, Provider } from '../types';
import { Badge } from '../components/Badge';
import { ConfirmModal } from '../components/ConfirmModal';
import { ErrorBanner } from '../components/EmptyState';

interface OutreachGeneratorPageProps {
  onDataChanged: () => void;
}

export const OutreachGeneratorPage: React.FC<OutreachGeneratorPageProps> = ({ onDataChanged }) => {
  const [providers, setProviders] = useState<Provider[]>([]);
  const [drafts, setDrafts] = useState<OutreachRecord[]>([]);

  const [selectedProviderId, setSelectedProviderId] = useState<number | ''>('');
  const [recipientName, setRecipientName] = useState('');
  const [providerName, setProviderName] = useState('');
  const [specialty, setSpecialty] = useState('Psychiatry');
  const [channel, setChannel] = useState<OutreachChannel>('Email');
  const [purpose, setPurpose] = useState(
    'Request a brief 15-minute exploratory conversation to understand outpatient brain health workflow priorities.'
  );
  const [verifiedContext, setVerifiedContext] = useState('');
  const [variationSeed, setVariationSeed] = useState(0);

  const [subjectLine, setSubjectLine] = useState('');
  const [messageBody, setMessageBody] = useState('');
  const [metaModel, setMetaModel] = useState<string>('');
  const [isAiGen, setIsAiGen] = useState(false);
  const [fallbackReason, setFallbackReason] = useState<string | null>(null);
  const [complianceNotes, setComplianceNotes] = useState<string[]>([]);

  const [generating, setGenerating] = useState(false);
  const [saving, setSaving] = useState(false);
  const [copied, setCopied] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);
  const [deleteTarget, setDeleteTarget] = useState<OutreachRecord | null>(null);

  const loadData = async () => {
    try {
      const [pList, oList] = await Promise.all([api.listProviders(), api.listOutreach()]);
      setProviders(pList);
      setDrafts(oList);
    } catch (err: any) {
      setError(err.message || 'Failed to load outreach records');
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const handleSelectProvider = (val: string) => {
    if (!val) {
      setSelectedProviderId('');
      return;
    }
    const id = Number(val);
    setSelectedProviderId(id);
    const found = providers.find((p) => p.id === id);
    if (found) {
      setProviderName(found.provider_name);
      setSpecialty(found.specializations.split(',')[0]?.trim() || 'Psychiatry');
      setVerifiedContext(
        `${found.provider_type} in ${found.city} listing ${found.specializations}. Verification: ${found.verification_status}.`
      );
    }
  };

  const runGenerate = async (seedOverride?: number) => {
    if (!providerName.trim() || !purpose.trim()) {
      setError('Provider name and purpose of communication are required.');
      return;
    }
    const seed = seedOverride !== undefined ? seedOverride : variationSeed;
    setGenerating(true);
    setError(null);
    setNotice(null);
    try {
      const res = await api.generateOutreach({
        provider_id: selectedProviderId ? Number(selectedProviderId) : null,
        recipient_name: recipientName.trim() || 'Department Head / Practice Lead',
        provider_name: providerName.trim(),
        specialty: specialty.trim() || 'Psychiatry / Neurology',
        channel,
        purpose: purpose.trim(),
        verified_context: verifiedContext.trim(),
        variation_seed: seed,
      });
      setSubjectLine(res.subject_line || '');
      setMessageBody(res.message_body);
      setMetaModel(res.model_used);
      setIsAiGen(res.is_ai_generated);
      setFallbackReason(res.fallback_reason);
      setComplianceNotes(res.compliance_notes);
    } catch (err: any) {
      setError(err.message || 'Failed to generate message');
    } finally {
      setGenerating(false);
    }
  };

  const handleRegenerate = () => {
    const nextSeed = variationSeed + 1;
    setVariationSeed(nextSeed);
    runGenerate(nextSeed);
  };

  const handleCopy = async () => {
    const text = channel !== 'WhatsApp' && subjectLine ? `Subject: ${subjectLine}\n\n${messageBody}` : messageBody;
    try {
      await navigator.clipboard.writeText(text);
      setCopied(true);
      setTimeout(() => setCopied(false), 1800);
    } catch {
      setError('Could not access clipboard. Please copy manually.');
    }
  };

  const handleSaveDraft = async () => {
    if (!messageBody.trim()) {
      setError('Generate or write a message before saving.');
      return;
    }
    setSaving(true);
    setError(null);
    try {
      await api.saveOutreach({
        provider_id: selectedProviderId ? Number(selectedProviderId) : null,
        recipient_name: recipientName.trim() || 'Department Head / Practice Lead',
        provider_name: providerName.trim() || 'Unspecified Provider',
        specialty: specialty.trim() || 'Unknown',
        channel,
        purpose: purpose.trim(),
        verified_context: verifiedContext.trim(),
        subject_line: channel === 'WhatsApp' ? null : subjectLine.trim() || null,
        message_body: messageBody.trim(),
        status: 'Draft',
        model_used: metaModel || 'manual',
        is_ai_generated: isAiGen,
        is_demo: providers.find((p) => p.id === selectedProviderId)?.is_demo || false,
      });
      setNotice('Draft saved to database. Auto-sending is disabled — send manually after review.');
      await loadData();
      onDataChanged();
    } catch (err: any) {
      setError(err.message || 'Failed to save draft');
    } finally {
      setSaving(false);
    }
  };

  const handleUpdateDraftStatus = async (id: number, status: OutreachStatus) => {
    try {
      await api.updateOutreach(id, { status });
      await loadData();
    } catch (err: any) {
      setError(err.message || 'Failed to update status');
    }
  };

  const handleDeleteDraft = async () => {
    if (!deleteTarget) return;
    try {
      await api.deleteOutreach(deleteTarget.id);
      setDeleteTarget(null);
      await loadData();
      onDataChanged();
    } catch (err: any) {
      setError(err.message || 'Failed to delete draft');
    }
  };

  return (
    <div className="space-y-5">
      <div>
        <h2 className="text-lg font-semibold text-slate-900">AI Outreach Message Generator</h2>
        <p className="text-xs text-slate-500">
          Draft respectful, concise, compliant messages for Email, WhatsApp, or LinkedIn. Messages are never sent automatically.
        </p>
      </div>

      {error && <ErrorBanner message={error} onDismiss={() => setError(null)} />}
      {notice && (
        <div className="rounded-lg border border-emerald-200 bg-emerald-50 px-3.5 py-2 text-xs font-medium text-emerald-800 flex items-center justify-between">
          <span>{notice}</span>
          <button onClick={() => setNotice(null)} className="underline">Dismiss</button>
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
        {/* Inputs Panel */}
        <div className="card p-5 space-y-4">
          <h3 className="text-sm font-semibold text-slate-900">1. Outreach Context</h3>

          <div>
            <label className="label">Pre-fill from Provider Database (optional)</label>
            <select
              className="input"
              value={selectedProviderId}
              onChange={(e) => handleSelectProvider(e.target.value)}
            >
              <option value="">-- Enter manually --</option>
              {providers.map((p) => (
                <option key={p.id} value={p.id}>
                  {p.provider_name} ({p.city})
                </option>
              ))}
            </select>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div>
              <label className="label">Doctor / Decision-Maker Name</label>
              <input
                className="input"
                value={recipientName}
                onChange={(e) => setRecipientName(e.target.value)}
                placeholder="e.g., Head of Psychiatry Dept."
              />
            </div>
            <div>
              <label className="label">Provider Name *</label>
              <input
                className="input"
                value={providerName}
                onChange={(e) => setProviderName(e.target.value)}
                placeholder="Hospital or Clinic name"
              />
            </div>
            <div>
              <label className="label">Specialty</label>
              <input
                className="input"
                value={specialty}
                onChange={(e) => setSpecialty(e.target.value)}
                placeholder="Psychiatry / Neurology"
              />
            </div>
            <div>
              <label className="label">Communication Channel</label>
              <div className="grid grid-cols-3 gap-1.5">
                {(['Email', 'WhatsApp', 'LinkedIn'] as OutreachChannel[]).map((ch) => (
                  <button
                    key={ch}
                    type="button"
                    onClick={() => setChannel(ch)}
                    className={`rounded-lg border px-2 py-2 text-xs font-medium transition-colors ${
                      channel === ch
                        ? 'border-slate-900 bg-slate-900 text-white'
                        : 'border-slate-200 bg-white text-slate-600 hover:bg-slate-50'
                    }`}
                  >
                    {ch}
                  </button>
                ))}
              </div>
            </div>
          </div>

          <div>
            <label className="label">Purpose of Communication *</label>
            <textarea
              className="input min-h-[70px]"
              value={purpose}
              onChange={(e) => setPurpose(e.target.value)}
            />
          </div>

          <div>
            <label className="label">Relevant Verified Provider Information (only reference facts here)</label>
            <textarea
              className="input min-h-[75px]"
              value={verifiedContext}
              onChange={(e) => setVerifiedContext(e.target.value)}
              placeholder="Paste only verified facts (avoid assumptions or unverified claims)."
            />
          </div>

          <button className="btn-accent w-full" onClick={() => runGenerate()} disabled={generating}>
            <Sparkles className="h-4 w-4" />
            {generating ? 'Generating Draft...' : 'Generate Message'}
          </button>
        </div>

        {/* Editable Output Panel */}
        <div className="card p-5 space-y-4 flex flex-col">
          <div className="flex items-center justify-between gap-2">
            <h3 className="text-sm font-semibold text-slate-900">2. Editable Draft</h3>
            {metaModel && (
              <Badge tone={isAiGen ? 'emerald' : 'amber'}>
                {isAiGen ? `Gemini (${metaModel})` : 'Template Fallback'}
              </Badge>
            )}
          </div>

          {fallbackReason && (
            <div className="rounded-lg border border-amber-200 bg-amber-50 px-3 py-2 text-[11px] text-amber-900">
              {fallbackReason} Showing compliant deterministic template draft.
            </div>
          )}

          {channel !== 'WhatsApp' && (
            <div>
              <label className="label">Subject Line</label>
              <input
                className="input"
                value={subjectLine}
                onChange={(e) => setSubjectLine(e.target.value)}
                placeholder="Subject line will appear here..."
              />
            </div>
          )}

          <div className="flex-1 flex flex-col">
            <label className="label">Message Body (editable before use)</label>
            <textarea
              className="input flex-1 min-h-[240px] leading-relaxed font-normal"
              value={messageBody}
              onChange={(e) => setMessageBody(e.target.value)}
              placeholder="Click Generate Message to create a concise, respectful draft..."
            />
          </div>

          <div className="flex flex-wrap gap-2">
            <button className="btn-secondary flex-1" onClick={handleRegenerate} disabled={generating || !providerName}>
              <RefreshCw className="h-4 w-4" /> Regenerate
            </button>
            <button className="btn-secondary flex-1" onClick={handleCopy} disabled={!messageBody}>
              {copied ? <Check className="h-4 w-4 text-emerald-600" /> : <Copy className="h-4 w-4" />}
              {copied ? 'Copied!' : 'Copy Message'}
            </button>
            <button className="btn-primary flex-1" onClick={handleSaveDraft} disabled={saving || !messageBody}>
              <Save className="h-4 w-4" /> {saving ? 'Saving...' : 'Save Draft'}
            </button>
          </div>

          <div className="rounded-lg bg-slate-50 border border-slate-100 p-3 text-[11px] text-slate-600 space-y-1">
            <div className="font-semibold text-slate-700 flex items-center gap-1.5">
              <ShieldCheck className="h-3.5 w-3.5 text-emerald-600" /> Compliance Guardrails
            </div>
            {(complianceNotes.length > 0
              ? complianceNotes
              : [
                  'No exaggerated clinical claims or unsupported efficacy statements.',
                  'No implied existing relationship.',
                  'Draft-only workflow — review and send manually.',
                ]
            ).map((n, i) => (
              <div key={i}>• {n}</div>
            ))}
          </div>
        </div>
      </div>

      {/* Saved Drafts History */}
      <div className="card p-5 space-y-3">
        <h3 className="text-sm font-semibold text-slate-900">Saved Outreach Drafts ({drafts.length})</h3>
        {drafts.length === 0 ? (
          <p className="text-xs text-slate-500 py-4 text-center">No drafts saved yet.</p>
        ) : (
          <div className="space-y-3">
            {drafts.map((d) => (
              <div key={d.id} className="rounded-lg border border-slate-200 p-4 space-y-2">
                <div className="flex flex-wrap items-start justify-between gap-2">
                  <div>
                    <div className="flex flex-wrap items-center gap-2">
                      <span className="text-xs font-semibold text-slate-900">{d.recipient_name}</span>
                      <span className="text-xs text-slate-400">@</span>
                      <span className="text-xs text-slate-700">{d.provider_name}</span>
                      <Badge tone="blue">{d.channel}</Badge>
                      {d.is_demo && <Badge tone="amber">DEMO</Badge>}
                    </div>
                    {d.subject_line && (
                      <div className="text-xs text-slate-600 mt-1">
                        <span className="font-medium">Subject:</span> {d.subject_line}
                      </div>
                    )}
                  </div>
                  <div className="flex items-center gap-2">
                    <select
                      className="rounded-md border border-slate-200 bg-white px-2 py-1 text-xs"
                      value={d.status}
                      onChange={(e) => handleUpdateDraftStatus(d.id, e.target.value as OutreachStatus)}
                    >
                      {['Draft', 'Ready', 'Sent (Logged)', 'Replied', 'Archived'].map((st) => (
                        <option key={st} value={st}>{st}</option>
                      ))}
                    </select>
                    <button
                      onClick={() => setDeleteTarget(d)}
                      className="rounded p-1 text-rose-500 hover:bg-rose-50"
                      title="Delete Draft"
                    >
                      <Trash2 className="h-4 w-4" />
                    </button>
                  </div>
                </div>
                <p className="text-xs text-slate-600 whitespace-pre-wrap bg-slate-50 rounded-md p-2.5 border border-slate-100">
                  {d.message_body}
                </p>
              </div>
            ))}
          </div>
        )}
      </div>

      <ConfirmModal
        open={Boolean(deleteTarget)}
        title="Delete saved draft?"
        description="This outreach draft will be permanently removed."
        onConfirm={handleDeleteDraft}
        onCancel={() => setDeleteTarget(null)}
      />
    </div>
  );
};
