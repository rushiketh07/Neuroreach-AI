import React from 'react';

type Tone = 'slate' | 'blue' | 'emerald' | 'amber' | 'rose' | 'indigo' | 'violet';

const TONE_MAP: Record<Tone, string> = {
  slate: 'bg-slate-100 text-slate-700 border-slate-200',
  blue: 'bg-blue-50 text-blue-700 border-blue-200',
  emerald: 'bg-emerald-50 text-emerald-700 border-emerald-200',
  amber: 'bg-amber-50 text-amber-800 border-amber-200',
  rose: 'bg-rose-50 text-rose-700 border-rose-200',
  indigo: 'bg-indigo-50 text-indigo-700 border-indigo-200',
  violet: 'bg-violet-50 text-violet-700 border-violet-200',
};

export const Badge: React.FC<{ tone?: Tone; children: React.ReactNode; className?: string }> = ({
  tone = 'slate',
  children,
  className = '',
}) => (
  <span
    className={`inline-flex items-center gap-1 rounded-full border px-2 py-0.5 text-[11px] font-medium whitespace-nowrap ${TONE_MAP[tone]} ${className}`}
  >
    {children}
  </span>
);

export function verificationTone(status: string): Tone {
  if (status === 'Verified') return 'emerald';
  if (status === 'Partially Verified') return 'blue';
  if (status === 'Illustrative Demo') return 'amber';
  return 'slate';
}

export function priorityTone(category: string): Tone {
  if (category === 'High Priority') return 'emerald';
  if (category === 'Medium Priority') return 'blue';
  return 'slate';
}

export function leadStageTone(stage: string): Tone {
  switch (stage) {
    case 'Interested':
    case 'Meeting Scheduled':
    case 'Partnership Discussion':
    case 'Closed':
      return 'emerald';
    case 'Qualified':
    case 'Contacted':
      return 'blue';
    case 'Researching':
      return 'indigo';
    case 'Not Interested':
      return 'rose';
    default:
      return 'slate';
  }
}
