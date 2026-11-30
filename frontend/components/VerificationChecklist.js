'use client';

import React, { useState } from 'react';
import { ShieldCheck, CheckSquare, Square, AlertCircle, FileCheck2 } from 'lucide-react';

export default function VerificationChecklist({ markdownContent }) {
  // Extract checklist items from markdown if present (- [ ] item)
  const checklistRegex = /-\s+\[\s*\]\s*(.+)/g;
  const matches = [];
  let match;
  while ((match = checklistRegex.exec(markdownContent || '')) !== null) {
    matches.push(match[1].trim());
  }

  const [checkedItems, setCheckedItems] = useState({});
  const [isSignOffComplete, setIsSignOffComplete] = useState(false);

  if (matches.length === 0) return null;

  const toggleCheck = (idx) => {
    setCheckedItems((prev) => ({
      ...prev,
      [idx]: !prev[idx],
    }));
  };

  const allChecked = matches.length > 0 && matches.every((_, idx) => checkedItems[idx]);

  return (
    <div className="glass-panel" style={{ padding: '1.25rem', marginTop: '1.5rem', border: '1px solid rgba(245, 158, 11, 0.3)' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.75rem', flexWrap: 'wrap', gap: '0.5rem' }}>
        <h3 style={{ fontSize: '0.95rem', fontWeight: 600, color: '#fbbf24', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          <ShieldCheck size={18} />
          <span>Human-in-the-Loop Verification Required</span>
        </h3>
        <span className={isSignOffComplete ? 'badge badge-live' : 'badge badge-mock'}>
          {isSignOffComplete ? 'Verified by User' : 'Status: DRAFT'}
        </span>
      </div>

      <p style={{ fontSize: '0.8rem', color: '#cbd5e1', marginBottom: '1rem' }}>
        Before relying on this generated summary for financial filings or academic study, verify the source grounded facts below:
      </p>

      <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem', marginBottom: '1.25rem' }}>
        {matches.map((item, idx) => {
          const isChecked = !!checkedItems[idx];
          return (
            <div
              key={idx}
              onClick={() => toggleCheck(idx)}
              style={{
                display: 'flex',
                alignItems: 'flex-start',
                gap: '0.6rem',
                padding: '0.6rem 0.85rem',
                borderRadius: '8px',
                background: isChecked ? 'rgba(16, 185, 129, 0.1)' : 'rgba(15, 23, 42, 0.6)',
                border: `1px solid ${isChecked ? 'rgba(16, 185, 129, 0.3)' : 'rgba(148, 163, 184, 0.15)'}`,
                cursor: 'pointer',
                transition: 'all 0.2s ease',
              }}
            >
              {isChecked ? (
                <CheckSquare size={18} color="#34d399" style={{ marginTop: '2px', flexShrink: 0 }} />
              ) : (
                <Square size={18} color="#94a3b8" style={{ marginTop: '2px', flexShrink: 0 }} />
              )}
              <span style={{ fontSize: '0.85rem', color: isChecked ? '#f1f5f9' : '#cbd5e1', textDecoration: isChecked ? 'line-through' : 'none' }}>
                {item}
              </span>
            </div>
          );
        })}
      </div>

      <div style={{ display: 'flex', justifyContent: 'flex-end' }}>
        <button
          onClick={() => setIsSignOffComplete(!isSignOffComplete)}
          disabled={!allChecked && !isSignOffComplete}
          className="btn-primary"
          style={{
            background: isSignOffComplete
              ? 'rgba(16, 185, 129, 0.2)'
              : allChecked
              ? 'linear-gradient(135deg, #10b981, #059669)'
              : 'rgba(51, 65, 85, 0.5)',
            border: isSignOffComplete ? '1px solid #10b981' : 'none',
            fontSize: '0.85rem',
          }}
        >
          <FileCheck2 size={16} />
          <span>{isSignOffComplete ? 'Marked as Verified' : 'Complete Verification Sign-off'}</span>
        </button>
      </div>
    </div>
  );
}
