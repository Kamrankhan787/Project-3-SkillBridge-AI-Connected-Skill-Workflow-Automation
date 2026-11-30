'use client';

import React from 'react';
import { CheckCircle2, Clock, AlertCircle, HelpCircle } from 'lucide-react';

export default function WorkflowTracker({ steps }) {
  if (!steps || steps.length === 0) return null;

  const getStatusIcon = (status) => {
    switch (status) {
      case 'completed':
        return <CheckCircle2 size={16} color="#34d399" />;
      case 'in_progress':
        return <Clock size={16} color="#60a5fa" className="animate-spin" />;
      case 'needs_clarification':
        return <HelpCircle size={16} color="#fbbf24" />;
      case 'failed':
        return <AlertCircle size={16} color="#f87171" />;
      default:
        return <Clock size={16} color="#94a3b8" />;
    }
  };

  return (
    <div className="glass-panel" style={{ padding: '1.25rem', marginBottom: '1.5rem' }}>
      <h3 style={{ fontSize: '0.9rem', fontWeight: 600, color: 'var(--text-sub)', textTransform: 'uppercase', letterSpacing: '0.05em', marginBottom: '0.75rem' }}>
        Workflow Execution Pipeline
      </h3>
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '0.75rem' }}>
        {steps.map((step, idx) => (
          <div
            key={idx}
            style={{
              background: 'rgba(15, 23, 42, 0.6)',
              border: '1px solid rgba(148, 163, 184, 0.15)',
              borderRadius: '8px',
              padding: '0.75rem',
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.35rem' }}>
              {getStatusIcon(step.status)}
              <span style={{ fontWeight: 600, fontSize: '0.85rem', color: '#f1f5f9' }}>{step.step_name}</span>
            </div>
            <p style={{ fontSize: '0.75rem', color: '#94a3b8', lineHeight: 1.4 }}>{step.detail}</p>
          </div>
        ))}
      </div>
    </div>
  );
}
