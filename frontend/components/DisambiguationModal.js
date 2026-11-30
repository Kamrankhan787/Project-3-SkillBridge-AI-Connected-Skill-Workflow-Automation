'use client';

import React from 'react';
import { HelpCircle, FileText, ArrowRight, Calendar } from 'lucide-react';

export default function DisambiguationModal({ message, candidates, onSelectCandidate }) {
  if (!candidates || candidates.length === 0) return null;

  return (
    <div className="glass-panel" style={{ padding: '1.5rem', marginBottom: '1.5rem', border: '1px solid rgba(245, 158, 11, 0.4)', background: 'rgba(30, 41, 59, 0.9)' }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem', marginBottom: '0.75rem', color: '#fbbf24' }}>
        <HelpCircle size={22} />
        <h3 style={{ fontSize: '1.1rem', fontWeight: 700 }}>Clarification Needed: Multiple Matching Documents</h3>
      </div>

      <p style={{ fontSize: '0.9rem', color: '#f1f5f9', marginBottom: '1.25rem' }}>
        {message || 'SkillBridge AI identified multiple potential document matches. To prevent processing unrelated data, please select the target file below:'}
      </p>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: '1rem' }}>
        {candidates.map((cand) => (
          <div
            key={cand.id}
            style={{
              background: 'rgba(15, 23, 42, 0.8)',
              border: '1px solid rgba(148, 163, 184, 0.2)',
              borderRadius: '10px',
              padding: '1rem',
              display: 'flex',
              flexDirection: 'column',
              justifyContent: 'space-between',
              gap: '0.75rem',
            }}
          >
            <div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', fontWeight: 600, color: '#93c5fd', fontSize: '0.95rem', marginBottom: '0.35rem' }}>
                <FileText size={16} />
                <span>{cand.name}</span>
              </div>
              <div style={{ fontSize: '0.75rem', color: '#94a3b8', display: 'flex', flexDirection: 'column', gap: '0.2rem' }}>
                <span>ID: {cand.id}</span>
                <span>Format: {cand.mimeType}</span>
                {cand.modifiedTime && (
                  <span style={{ display: 'flex', alignItems: 'center', gap: '0.3rem' }}>
                    <Calendar size={12} />
                    Modified: {new Date(cand.modifiedTime).toLocaleString()}
                  </span>
                )}
              </div>
            </div>

            <button
              onClick={() => onSelectCandidate(cand.id)}
              className="btn-primary"
              style={{ width: '100%', justifyContent: 'center', fontSize: '0.85rem', padding: '0.5rem 1rem' }}
            >
              <span>Process This File</span>
              <ArrowRight size={14} />
            </button>
          </div>
        ))}
      </div>
    </div>
  );
}
