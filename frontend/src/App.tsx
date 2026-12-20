import React, { useCallback, useEffect, useState } from 'react';
import { api } from './api';
import type { DashboardSummary } from './types';
import { Layout, type NavKey } from './components/Layout';
import { DashboardPage } from './pages/DashboardPage';
import { MarketMappingPage } from './pages/MarketMappingPage';
import { AIResearchPage } from './pages/AIResearchPage';
import { LeadManagementPage } from './pages/LeadManagementPage';
import { OutreachGeneratorPage } from './pages/OutreachGeneratorPage';
import { ExperimentsPage } from './pages/ExperimentsPage';
import { ErrorBanner } from './components/EmptyState';

export function App() {
  const [activePage, setActivePage] = useState<NavKey>('dashboard');
  const [summary, setSummary] = useState<DashboardSummary | null>(null);
  const [loading, setLoading] = useState(true);
  const [apiError, setApiError] = useState<string | null>(null);
  const [researchProviderId, setResearchProviderId] = useState<number | null>(null);

  const loadSummary = useCallback(async () => {
    setLoading(true);
    setApiError(null);
    try {
      const data = await api.getDashboardSummary();
      setSummary(data);
    } catch (err: any) {
      setApiError(err.message || 'Cannot reach backend API. Ensure FastAPI is running on port 8000.');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadSummary();
  }, [loadSummary]);

  const handleOpenResearch = (providerId: number) => {
    setResearchProviderId(providerId);
    setActivePage('research');
  };

  return (
    <Layout
      activePage={activePage}
      onNavigate={setActivePage}
      hasDemoData={Boolean(summary?.has_demo_data)}
      geminiMode={summary?.system?.gemini?.mode}
      dbBackend={summary?.system?.database_backend}
    >
      {apiError && (
        <div className="mb-4">
          <ErrorBanner message={apiError} onDismiss={() => setApiError(null)} />
        </div>
      )}

      {activePage === 'dashboard' && (
        <DashboardPage data={summary} loading={loading} onNavigate={setActivePage} />
      )}
      {activePage === 'market' && (
        <MarketMappingPage
          onOpenResearch={handleOpenResearch}
          onLeadCreated={() => loadSummary()}
          onDataChanged={() => loadSummary()}
        />
      )}
      {activePage === 'research' && (
        <AIResearchPage
          initialProviderId={researchProviderId}
          onDataChanged={() => loadSummary()}
        />
      )}
      {activePage === 'leads' && (
        <LeadManagementPage onDataChanged={() => loadSummary()} />
      )}
      {activePage === 'outreach' && (
        <OutreachGeneratorPage onDataChanged={() => loadSummary()} />
      )}
      {activePage === 'experiments' && (
        <ExperimentsPage onDataChanged={() => loadSummary()} />
      )}
    </Layout>
  );
}

export default App;
