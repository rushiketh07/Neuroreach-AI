import React from 'react';
import { AlertCircle, Inbox } from 'lucide-react';

export const EmptyState: React.FC<{
  title: string;
  description: string;
  action?: React.ReactNode;
}> = ({ title, description, action }) => (
  <div className="flex flex-col items-center justify-center rounded-xl border border-dashed border-slate-200 bg-white px-6 py-12 text-center">
    <div className="mb-3 rounded-full bg-slate-100 p-3 text-slate-400">
      <Inbox className="h-5 w-5" />
    </div>
    <h4 className="text-sm font-semibold text-slate-900">{title}</h4>
    <p className="mt-1 max-w-sm text-xs text-slate-500">{description}</p>
    {action && <div className="mt-4">{action}</div>}
  </div>
);

export const ErrorBanner: React.FC<{ message: string; onDismiss?: () => void }> = ({ message, onDismiss }) => (
  <div className="flex items-start gap-2.5 rounded-lg border border-rose-200 bg-rose-50 px-3.5 py-2.5 text-sm text-rose-800">
    <AlertCircle className="mt-0.5 h-4 w-4 shrink-0 text-rose-600" />
    <span className="flex-1">{message}</span>
    {onDismiss && (
      <button onClick={onDismiss} className="text-xs font-medium text-rose-700 underline">
        Dismiss
      </button>
    )}
  </div>
);
