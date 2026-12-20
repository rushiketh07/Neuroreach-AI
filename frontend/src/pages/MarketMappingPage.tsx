import React, { useEffect, useRef, useState } from 'react';
import {
  Download,
  Edit3,
  ExternalLink,
  Eye,
  Plus,
  Search,
  Sparkles,
  Trash2,
  Upload,
  UserPlus,
  X,
} from 'lucide-react';
import { api } from '../api';
import type { Provider, ProviderType, VerificationStatus } from '../types';
import { Badge, verificationTone } from '../components/Badge';
import { ConfirmModal } from '../components/ConfirmModal';
import { EmptyState, ErrorBanner } from '../components/EmptyState';

interface MarketMappingPageProps {
  onOpenResearch: (providerId: number) => void;
  onLeadCreated: () => void;
  onDataChanged: () => void;
}

const EMPTY_FORM: Partial<Provider> = {
  provider_name: '',
  provider_type: 'Hospital',
  city: 'Hyderabad',
  locality: '',
  specializations: '',
  website: '',
  contact_details: '',
  source_url: '',
  verification_status: 'Unverified',
  research_notes: '',
  is_demo: false,
};

export const MarketMappingPage: React.FC<MarketMappingPageProps> = ({
  onOpenResearch,
  onLeadCreated,
  onDataChanged,
}) => {
  const [providers, setProviders] = useState<Provider[]>([]);
  const [filtersMeta, setFiltersMeta] = useState<{ cities: string[]; provider_types: string[]; specialties: string[] }>({
    cities: [],
    provider_types: [],
    specialties: [],
  });
  const [search, setSearch] = useState('');
  const [city, setCity] = useState('All');
  const [specialty, setSpecialty] = useState('All');
  const [providerType, setProviderType] = useState('All');

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);

  const [modalOpen, setModalOpen] = useState(false);
  const [editingId, setEditingId] = useState<number | null>(null);
  const [form, setForm] = useState<Partial<Provider>>(EMPTY_FORM);
  const [saving, setSaving] = useState(false);

  const [detailProvider, setDetailProvider] = useState<Provider | null>(null);
  const [deleteTarget, setDeleteTarget] = useState<Provider | null>(null);
  const [deleting, setDeleting] = useState(false);

  const fileInputRef = useRef<HTMLInputElement>(null);

  const loadData = async () => {
    setLoading(true);
    setError(null);
    try {
      const [list, meta] = await Promise.all([
        api.listProviders({ search, city, specialty, provider_type: providerType }),
        api.getProviderFilters(),
      ]);
      setProviders(list);
      setFiltersMeta(meta);
    } catch (err: any) {
      setError(err.message || 'Failed to load providers');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    const t = setTimeout(loadData, 180);
    return () => clearTimeout(t);
  }, [search, city, specialty, providerType]);

  const openAdd = () => {
    setEditingId(null);
    setForm(EMPTY_FORM);
    setModalOpen(true);
  };

  const openEdit = (p: Provider) => {
    setEditingId(p.id);
    setForm({
      provider_name: p.provider_name,
      provider_type: p.provider_type,
      city: p.city,
      locality: p.locality || '',
      specializations: p.specializations,
      website: p.website || '',
      contact_details: p.contact_details || '',
      source_url: p.source_url || '',
      verification_status: p.verification_status,
      research_notes: p.research_notes || '',
      is_demo: p.is_demo,
    });
    setModalOpen(true);
  };

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    setError(null);
    try {
      if (editingId) {
        await api.updateProvider(editingId, form);
        setNotice(`Updated provider "${form.provider_name}".`);
      } else {
        await api.createProvider(form);
        setNotice(`Added provider "${form.provider_name}".`);
      }
      setModalOpen(false);
      await loadData();
      onDataChanged();
    } catch (err: any) {
      setError(err.message || 'Failed to save provider');
    } finally {
      setSaving(false);
    }
  };

  const handleDelete = async () => {
    if (!deleteTarget) return;
    setDeleting(true);
    setError(null);
    try {
      await api.deleteProvider(deleteTarget.id);
      setNotice(`Deleted "${deleteTarget.provider_name}".`);
      setDeleteTarget(null);
      if (detailProvider?.id === deleteTarget.id) setDetailProvider(null);
      await loadData();
      onDataChanged();
    } catch (err: any) {
      setError(err.message || 'Failed to delete provider');
    } finally {
      setDeleting(false);
    }
  };

  const handleCsvImport = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setError(null);
    setNotice(null);
    try {
      const res = await api.importProvidersCsv(file);
      setNotice(
        `CSV import complete: ${res.imported_count} added${res.skipped_count ? `, ${res.skipped_count} skipped` : ''}.`
      );
      if (res.errors.length > 0) {
        setError(`Skipped rows: ${res.errors.slice(0, 3).join(' | ')}`);
      }
      await loadData();
      onDataChanged();
    } catch (err: any) {
      setError(err.message || 'CSV import failed');
    } finally {
      if (fileInputRef.current) fileInputRef.current.value = '';
    }
  };

  const handleConvertToLead = async (p: Provider) => {
    setError(null);
    try {
      await api.createLead({
        provider_id: p.id,
        lead_status: 'New',
        assigned_notes: `Converted from Market Mapping on ${new Date().toLocaleDateString()}.`,
      });
      setNotice(`Converted "${p.provider_name}" into a BD Lead.`);
      await loadData();
      onDataChanged();
      onLeadCreated();
    } catch (err: any) {
      setError(err.message || 'Failed to convert to lead');
    }
  };

  const exportUrl = api.getExportCsvUrl({ search, city, specialty, provider_type: providerType });

  return (
    <div className="space-y-5">
      {/* Header Toolbar */}
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="text-lg font-semibold text-slate-900">Healthcare Market Mapping</h2>
          <p className="text-xs text-slate-500">
            Manage hospitals, clinics, and mental health centres. No unrestricted scraping — verify public URLs manually.
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <input ref={fileInputRef} type="file" accept=".csv" className="hidden" onChange={handleCsvImport} />
          <button className="btn-secondary" onClick={() => fileInputRef.current?.click()}>
            <Upload className="h-4 w-4" /> Import CSV
          </button>
          <a href={exportUrl} className="btn-secondary" download="neuroreach_providers_export.csv">
            <Download className="h-4 w-4" /> Export CSV
          </a>
          <button className="btn-primary" onClick={openAdd}>
            <Plus className="h-4 w-4" /> Add Provider
          </button>
        </div>
      </div>

      {error && <ErrorBanner message={error} onDismiss={() => setError(null)} />}
      {notice && (
        <div className="rounded-lg border border-emerald-200 bg-emerald-50 px-3.5 py-2 text-xs font-medium text-emerald-800 flex items-center justify-between">
          <span>{notice}</span>
          <button onClick={() => setNotice(null)} className="underline">Dismiss</button>
        </div>
      )}

      {/* Search & Filter Bar */}
      <div className="card p-4 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-3">
        <div className="lg:col-span-2 relative">
          <Search className="absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
          <input
            className="input pl-9"
            placeholder="Search by provider name, locality, notes..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </div>
        <select className="input" value={city} onChange={(e) => setCity(e.target.value)}>
          <option value="All">All Cities</option>
          {filtersMeta.cities.map((c) => (
            <option key={c} value={c}>{c}</option>
          ))}
        </select>
        <select className="input" value={specialty} onChange={(e) => setSpecialty(e.target.value)}>
          <option value="All">All Specialties</option>
          {filtersMeta.specialties.map((s) => (
            <option key={s} value={s}>{s}</option>
          ))}
        </select>
        <select className="input" value={providerType} onChange={(e) => setProviderType(e.target.value)}>
          <option value="All">All Types</option>
          {['Hospital', 'Clinic', 'Mental Health Centre', 'Other'].map((t) => (
            <option key={t} value={t}>{t}</option>
          ))}
        </select>
      </div>

      {/* Table */}
      <div className="card overflow-hidden">
        <div className="px-4 py-2.5 border-b border-slate-100 bg-slate-50/70 flex items-center justify-between text-xs text-slate-500">
          <span>{loading ? 'Loading providers...' : `Showing ${providers.length} provider record(s)`}</span>
          {(search || city !== 'All' || specialty !== 'All' || providerType !== 'All') && (
            <button
              className="text-brand-600 font-medium hover:underline"
              onClick={() => {
                setSearch('');
                setCity('All');
                setSpecialty('All');
                setProviderType('All');
              }}
            >
              Reset filters
            </button>
          )}
        </div>

        {!loading && providers.length === 0 ? (
          <div className="p-6">
            <EmptyState
              title="No providers match your filters"
              description="Try adjusting your search query, or add a new provider / import a CSV file."
              action={
                <button className="btn-primary" onClick={openAdd}>
                  <Plus className="h-4 w-4" /> Add Provider
                </button>
              }
            />
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse text-sm">
              <thead>
                <tr className="border-b border-slate-200 bg-slate-50/50 text-[11px] font-semibold uppercase tracking-wide text-slate-500">
                  <th className="px-4 py-3">Provider</th>
                  <th className="px-4 py-3">Type</th>
                  <th className="px-4 py-3">Location</th>
                  <th className="px-4 py-3">Specializations</th>
                  <th className="px-4 py-3">Status</th>
                  <th className="px-4 py-3 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {providers.map((p) => (
                  <tr key={p.id} className="hover:bg-slate-50/70 transition-colors">
                    <td className="px-4 py-3 min-w-[210px]">
                      <div className="font-medium text-slate-900">{p.provider_name}</div>
                      <div className="mt-0.5 flex items-center gap-2 text-[11px] text-slate-400">
                        <span>{p.lead_count} lead(s)</span>
                        <span>·</span>
                        <span>{p.research_count} report(s)</span>
                      </div>
                    </td>
                    <td className="px-4 py-3 whitespace-nowrap">
                      <Badge tone="slate">{p.provider_type}</Badge>
                    </td>
                    <td className="px-4 py-3 whitespace-nowrap">
                      <div className="text-xs font-medium text-slate-800">{p.city}</div>
                      <div className="text-[11px] text-slate-500">{p.locality || 'Unknown'}</div>
                    </td>
                    <td className="px-4 py-3 max-w-[230px]">
                      <div className="text-xs text-slate-700 truncate" title={p.specializations}>
                        {p.specializations}
                      </div>
                    </td>
                    <td className="px-4 py-3 whitespace-nowrap">
                      <Badge tone={verificationTone(p.verification_status)}>{p.verification_status}</Badge>
                    </td>
                    <td className="px-4 py-3 whitespace-nowrap text-right">
                      <div className="inline-flex items-center gap-1">
                        <button
                          onClick={() => setDetailProvider(p)}
                          title="View Details"
                          className="rounded p-1.5 text-slate-500 hover:bg-slate-100 hover:text-slate-900"
                        >
                          <Eye className="h-4 w-4" />
                        </button>
                        <button
                          onClick={() => onOpenResearch(p.id)}
                          title="Analyze Provider (AI Research)"
                          className="rounded p-1.5 text-brand-600 hover:bg-brand-50"
                        >
                          <Sparkles className="h-4 w-4" />
                        </button>
                        <button
                          onClick={() => handleConvertToLead(p)}
                          title="Convert to Lead"
                          className="rounded p-1.5 text-emerald-600 hover:bg-emerald-50"
                        >
                          <UserPlus className="h-4 w-4" />
                        </button>
                        <button
                          onClick={() => openEdit(p)}
                          title="Edit"
                          className="rounded p-1.5 text-slate-500 hover:bg-slate-100 hover:text-slate-900"
                        >
                          <Edit3 className="h-4 w-4" />
                        </button>
                        <button
                          onClick={() => setDeleteTarget(p)}
                          title="Delete"
                          className="rounded p-1.5 text-rose-500 hover:bg-rose-50"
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

      {/* Add / Edit Modal */}
      {modalOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/40 p-4">
          <div className="card w-full max-w-2xl max-h-[90vh] overflow-y-auto p-6 shadow-xl">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-base font-semibold text-slate-900">
                {editingId ? 'Edit Provider Record' : 'Add Healthcare Provider'}
              </h3>
              <button onClick={() => setModalOpen(false)} className="text-slate-400 hover:text-slate-600">
                <X className="h-4 w-4" />
              </button>
            </div>
            <form onSubmit={handleSave} className="space-y-4">
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <div className="sm:col-span-2">
                  <label className="label">Provider Name *</label>
                  <input
                    className="input"
                    required
                    value={form.provider_name || ''}
                    onChange={(e) => setForm({ ...form, provider_name: e.target.value })}
                    placeholder="e.g., Official Hospital / Clinic Name"
                  />
                </div>
                <div>
                  <label className="label">Provider Type *</label>
                  <select
                    className="input"
                    value={form.provider_type}
                    onChange={(e) => setForm({ ...form, provider_type: e.target.value as ProviderType })}
                  >
                    <option value="Hospital">Hospital</option>
                    <option value="Clinic">Clinic</option>
                    <option value="Mental Health Centre">Mental Health Centre</option>
                    <option value="Other">Other</option>
                  </select>
                </div>
                <div>
                  <label className="label">Verification Status *</label>
                  <select
                    className="input"
                    value={form.verification_status}
                    onChange={(e) =>
                      setForm({ ...form, verification_status: e.target.value as VerificationStatus })
                    }
                  >
                    <option value="Unverified">Unverified</option>
                    <option value="Partially Verified">Partially Verified</option>
                    <option value="Verified">Verified</option>
                    <option value="Illustrative Demo">Illustrative Demo</option>
                  </select>
                </div>
                <div>
                  <label className="label">City *</label>
                  <input
                    className="input"
                    required
                    value={form.city || ''}
                    onChange={(e) => setForm({ ...form, city: e.target.value })}
                    placeholder="Hyderabad"
                  />
                </div>
                <div>
                  <label className="label">Locality</label>
                  <input
                    className="input"
                    value={form.locality || ''}
                    onChange={(e) => setForm({ ...form, locality: e.target.value })}
                    placeholder="Area / Neighborhood (or Unknown)"
                  />
                </div>
                <div className="sm:col-span-2">
                  <label className="label">Specializations (comma-separated) *</label>
                  <input
                    className="input"
                    required
                    value={form.specializations || ''}
                    onChange={(e) => setForm({ ...form, specializations: e.target.value })}
                    placeholder="Psychiatry, Neurology, Clinical Psychology"
                  />
                </div>
                <div>
                  <label className="label">Website</label>
                  <input
                    className="input"
                    value={form.website || ''}
                    onChange={(e) => setForm({ ...form, website: e.target.value })}
                    placeholder="https://..."
                  />
                </div>
                <div>
                  <label className="label">Source URL (for verification)</label>
                  <input
                    className="input"
                    value={form.source_url || ''}
                    onChange={(e) => setForm({ ...form, source_url: e.target.value })}
                    placeholder="https://..."
                  />
                </div>
                <div className="sm:col-span-2">
                  <label className="label">Publicly Available Contact Details</label>
                  <input
                    className="input"
                    value={form.contact_details || ''}
                    onChange={(e) => setForm({ ...form, contact_details: e.target.value })}
                    placeholder="Official reception phone / department email (if publicly listed)"
                  />
                </div>
                <div className="sm:col-span-2">
                  <label className="label">Research Notes</label>
                  <textarea
                    className="input min-h-[80px]"
                    value={form.research_notes || ''}
                    onChange={(e) => setForm({ ...form, research_notes: e.target.value })}
                    placeholder="Document only verified observations; clearly mark assumptions."
                  />
                </div>
              </div>

              <div className="flex items-center justify-between pt-2 border-t border-slate-100">
                <label className="inline-flex items-center gap-2 text-xs text-slate-600">
                  <input
                    type="checkbox"
                    checked={Boolean(form.is_demo)}
                    onChange={(e) => setForm({ ...form, is_demo: e.target.checked })}
                  />
                  Mark as illustrative demo record
                </label>
                <div className="flex gap-2">
                  <button type="button" className="btn-secondary" onClick={() => setModalOpen(false)}>
                    Cancel
                  </button>
                  <button type="submit" className="btn-primary" disabled={saving}>
                    {saving ? 'Saving...' : editingId ? 'Save Changes' : 'Create Provider'}
                  </button>
                </div>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Detail Slide-over Modal */}
      {detailProvider && (
        <div className="fixed inset-0 z-50 flex justify-end bg-slate-900/30">
          <div className="w-full max-w-lg bg-white h-full shadow-2xl border-l border-slate-200 overflow-y-auto p-6 flex flex-col justify-between">
            <div className="space-y-5">
              <div className="flex items-start justify-between gap-3">
                <div>
                  <Badge tone={verificationTone(detailProvider.verification_status)}>
                    {detailProvider.verification_status}
                  </Badge>
                  <h3 className="mt-2 text-lg font-semibold text-slate-900">{detailProvider.provider_name}</h3>
                  <p className="text-xs text-slate-500">
                    {detailProvider.provider_type} · {detailProvider.city} ({detailProvider.locality || 'Unknown'})
                  </p>
                </div>
                <button onClick={() => setDetailProvider(null)} className="text-slate-400 hover:text-slate-600">
                  <X className="h-5 w-5" />
                </button>
              </div>

              <div className="grid grid-cols-1 gap-3 text-sm">
                <div className="rounded-lg bg-slate-50 p-3 border border-slate-100">
                  <div className="text-[11px] font-medium text-slate-500 uppercase">Specializations</div>
                  <div className="mt-1 text-slate-800">{detailProvider.specializations}</div>
                </div>
                <div className="rounded-lg bg-slate-50 p-3 border border-slate-100">
                  <div className="text-[11px] font-medium text-slate-500 uppercase">Public Contact Details</div>
                  <div className="mt-1 text-slate-800">{detailProvider.contact_details || 'Unknown'}</div>
                </div>
                <div className="rounded-lg bg-slate-50 p-3 border border-slate-100 space-y-2">
                  <div>
                    <div className="text-[11px] font-medium text-slate-500 uppercase">Official Website</div>
                    {detailProvider.website ? (
                      <a
                        href={detailProvider.website}
                        target="_blank"
                        rel="noreferrer"
                        className="mt-0.5 inline-flex items-center gap-1 text-xs text-brand-600 hover:underline break-all"
                      >
                        {detailProvider.website} <ExternalLink className="h-3 w-3 shrink-0" />
                      </a>
                    ) : (
                      <div className="text-xs text-slate-500">Unknown</div>
                    )}
                  </div>
                  <div>
                    <div className="text-[11px] font-medium text-slate-500 uppercase">Source URL</div>
                    {detailProvider.source_url ? (
                      <a
                        href={detailProvider.source_url}
                        target="_blank"
                        rel="noreferrer"
                        className="mt-0.5 inline-flex items-center gap-1 text-xs text-brand-600 hover:underline break-all"
                      >
                        {detailProvider.source_url} <ExternalLink className="h-3 w-3 shrink-0" />
                      </a>
                    ) : (
                      <div className="text-xs text-slate-500">Not recorded</div>
                    )}
                  </div>
                </div>
                <div className="rounded-lg bg-slate-50 p-3 border border-slate-100">
                  <div className="text-[11px] font-medium text-slate-500 uppercase">Research Notes</div>
                  <div className="mt-1 text-xs text-slate-700 whitespace-pre-wrap">
                    {detailProvider.research_notes || 'No research notes recorded yet.'}
                  </div>
                </div>
              </div>
            </div>

            <div className="mt-6 pt-4 border-t border-slate-200 flex flex-wrap gap-2">
              <button
                className="btn-accent flex-1"
                onClick={() => {
                  const id = detailProvider.id;
                  setDetailProvider(null);
                  onOpenResearch(id);
                }}
              >
                <Sparkles className="h-4 w-4" /> Analyze Provider
              </button>
              <button
                className="btn-primary flex-1"
                onClick={() => handleConvertToLead(detailProvider)}
              >
                <UserPlus className="h-4 w-4" /> Convert to Lead
              </button>
            </div>
          </div>
        </div>
      )}

      <ConfirmModal
        open={Boolean(deleteTarget)}
        title="Delete provider record?"
        description={`This will permanently remove "${deleteTarget?.provider_name}" along with its linked research reports and leads.`}
        loading={deleting}
        onConfirm={handleDelete}
        onCancel={() => setDeleteTarget(null)}
      />
    </div>
  );
};
