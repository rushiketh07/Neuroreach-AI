import React, { useState } from 'react';
import {
  Activity,
  Building2,
  FlaskConical,
  LayoutDashboard,
  Mail,
  Menu,
  Sparkles,
  Users,
  X,
} from 'lucide-react';

export type NavKey = 'dashboard' | 'market' | 'research' | 'leads' | 'outreach' | 'experiments';

interface LayoutProps {
  activePage: NavKey;
  onNavigate: (page: NavKey) => void;
  hasDemoData: boolean;
  geminiMode?: string;
  dbBackend?: string;
  children: React.ReactNode;
}

const NAV_ITEMS: { key: NavKey; label: string; icon: React.ComponentType<{ className?: string }> }[] = [
  { key: 'dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { key: 'market', label: 'Market Mapping', icon: Building2 },
  { key: 'research', label: 'AI Research', icon: Sparkles },
  { key: 'leads', label: 'Lead Management', icon: Users },
  { key: 'outreach', label: 'Outreach Generator', icon: Mail },
  { key: 'experiments', label: 'GTM Experiments', icon: FlaskConical },
];

export const Layout: React.FC<LayoutProps> = ({
  activePage,
  onNavigate,
  hasDemoData,
  geminiMode,
  dbBackend,
  children,
}) => {
  const [mobileOpen, setMobileOpen] = useState(false);

  const handleSelect = (key: NavKey) => {
    onNavigate(key);
    setMobileOpen(false);
  };

  const sidebarContent = (
    <div className="flex h-full flex-col justify-between bg-white border-r border-slate-200">
      <div>
        <div className="flex items-center gap-2.5 px-5 py-5 border-b border-slate-100">
          <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-slate-900 text-white">
            <Activity className="h-4 w-4" />
          </div>
          <div>
            <div className="text-sm font-semibold tracking-tight text-slate-900">NeuroReach AI</div>
            <div className="text-[11px] text-slate-500">Healthcare GTM MVP</div>
          </div>
        </div>

        <nav className="mt-4 space-y-1 px-3">
          {NAV_ITEMS.map(({ key, label, icon: Icon }) => {
            const active = activePage === key;
            return (
              <button
                key={key}
                onClick={() => handleSelect(key)}
                className={`flex w-full items-center gap-2.5 rounded-lg px-3 py-2 text-sm font-medium transition-colors ${
                  active
                    ? 'bg-slate-900 text-white'
                    : 'text-slate-600 hover:bg-slate-100 hover:text-slate-900'
                }`}
              >
                <Icon className="h-4 w-4 shrink-0" />
                <span>{label}</span>
              </button>
            );
          })}
        </nav>
      </div>

      <div className="border-t border-slate-100 p-4 space-y-2.5">
        <div className="rounded-lg bg-slate-50 border border-slate-200/70 p-2.5 text-[11px] text-slate-600 space-y-1">
          <div className="flex items-center justify-between">
            <span className="text-slate-500">AI Engine</span>
            <span className={`font-medium ${geminiMode === 'live' ? 'text-emerald-700' : 'text-amber-700'}`}>
              {geminiMode === 'live' ? 'Gemini Live' : 'Fallback Mode'}
            </span>
          </div>
          <div className="flex items-center justify-between">
            <span className="text-slate-500">Database</span>
            <span className="font-medium text-slate-700">{dbBackend || 'Connecting...'}</span>
          </div>
        </div>
        <p className="text-[10px] leading-relaxed text-slate-400">
          Independent portfolio prototype for market research &amp; BD workflows. Not an official Marbles Health product and not a clinical tool.
        </p>
      </div>
    </div>
  );

  const currentLabel = NAV_ITEMS.find((n) => n.key === activePage)?.label || 'Dashboard';

  return (
    <div className="min-h-screen flex bg-slate-50 text-slate-900">
      {/* Desktop Sidebar */}
      <aside className="hidden lg:block lg:w-64 lg:shrink-0 lg:fixed lg:inset-y-0 lg:left-0 z-20">
        {sidebarContent}
      </aside>

      {/* Mobile Drawer */}
      {mobileOpen && (
        <div className="fixed inset-0 z-40 flex lg:hidden">
          <div className="fixed inset-0 bg-slate-900/40" onClick={() => setMobileOpen(false)} />
          <div className="relative z-50 w-64 max-w-[80vw]">
            <button
              onClick={() => setMobileOpen(false)}
              className="absolute right-3 top-4 rounded-lg p-1 text-slate-500 hover:bg-slate-100"
              aria-label="Close navigation"
            >
              <X className="h-4 w-4" />
            </button>
            {sidebarContent}
          </div>
        </div>
      )}

      {/* Main Content */}
      <div className="flex-1 lg:pl-64 flex flex-col min-w-0">
        <header className="sticky top-0 z-10 flex h-14 items-center justify-between border-b border-slate-200 bg-white/95 backdrop-blur px-4 sm:px-6">
          <div className="flex items-center gap-3">
            <button
              onClick={() => setMobileOpen(true)}
              className="rounded-lg p-1.5 text-slate-600 hover:bg-slate-100 lg:hidden"
              aria-label="Open menu"
            >
              <Menu className="h-5 w-5" />
            </button>
            <h1 className="text-sm sm:text-base font-semibold text-slate-900">{currentLabel}</h1>
          </div>

          <div className="flex items-center gap-2">
            {hasDemoData && (
              <span className="inline-flex items-center gap-1 rounded-full border border-amber-200 bg-amber-50 px-2.5 py-0.5 text-[11px] font-semibold text-amber-800">
                DEMO DATA
              </span>
            )}
            <span className="hidden sm:inline text-xs text-slate-500">
              No clinical recommendations
            </span>
          </div>
        </header>

        <main className="flex-1 p-4 sm:p-6 max-w-7xl w-full mx-auto">{children}</main>
      </div>
    </div>
  );
};
