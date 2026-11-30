'use client';

import React from 'react';
import { FileText, ExternalLink, Link2, Calendar, HardDrive } from 'lucide-react';

export default function EvidenceViewer({ sourceDocument, evidence }) {
  if (!sourceDocument && !evidence) return null;

  return (
    <div className="glass-panel" style={{ padding: '1.25rem', marginTop: '1.5rem' }}>
      <h3 style={{ fontSize: '0.95rem', fontWeight: 600, color: 'var(--text-sub)', marginBottom: '0.75rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
        <FileText size={18} color="#60a5fa" />
        <span>Source Document & Grounded Evidence</span>
      </h3>

      {sourceDocument && (
        <div style={{ background: 'rgba(15, 23, 42, 0.7)', borderRadius: '10px', padding: '1rem', border: '1px solid rgba(148, 163, 184, 0.15)', marginBottom: '1rem' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', flexWrap: 'wrap', gap: '0.5rem' }}>
            <div>
              <div style={{ fontWeight: 700, fontSize: '1rem', color: '#f8fafc', marginBottom: '0.25rem' }}>
                {sourceDocument.name}
              </div>
              <div style={{ fontSize: '0.8rem', color: '#94a3b8', display: 'flex', gap: '1rem', flexWrap: 'wrap' }}>
                <span>ID: {sourceDocument.id}</span>
                <span>Type: {sourceDocument.mimeType}</span>
                {sourceDocument.modifiedTime && (
                  <span style={{ display: 'flex', alignItems: 'center', gap: '0.25rem' }}>
                    <Calendar size={12} />
                    {new Date(sourceDocument.modifiedTime).toLocaleDateString()}
                  </span>
                )}
              </div>
            </div>

            {sourceDocument.webViewLink && (
              <a
                href={sourceDocument.webViewLink}
                target="_blank"
                rel="noreferrer"
                style={{ display: 'inline-flex', alignItems: 'center', gap: '0.35rem', color: '#60a5fa', fontSize: '0.8rem', textDecoration: 'none' }}
              >
                <span>Open in Google Drive</span>
                <ExternalLink size={12} />
              </a>
            )}
          </div>
        </div>
      )}

      {evidence?.citations && evidence.citations.length > 0 && (
        <div>
          <div style={{ fontSize: '0.85rem', fontWeight: 600, color: '#cbd5e1', marginBottom: '0.5rem' }}>
            Traceable Citation Anchors ({evidence.citations.length})
          </div>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '0.75rem' }}>
            {evidence.citations.map((cit, idx) => (
              <div
                key={idx}
                style={{
                  background: 'rgba(15, 23, 42, 0.5)',
                  border: '1px solid rgba(148, 163, 184, 0.1)',
                  borderRadius: '8px',
                  padding: '0.75rem',
                }}
              >
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.35rem', fontSize: '0.75rem', fontWeight: 600, color: '#38bdf8', marginBottom: '0.35rem' }}>
                  <Link2 size={12} />
                  <span>{cit.location_label}</span>
                </div>
                <div style={{ fontSize: '0.8rem', color: '#e2e8f0', fontStyle: 'italic', marginBottom: '0.35rem', background: 'rgba(0,0,0,0.2)', padding: '0.4rem', borderRadius: '4px' }}>
                  "{cit.excerpt}"
                </div>
                {cit.relevance_to_claim && (
                  <div style={{ fontSize: '0.75rem', color: '#94a3b8' }}>
                    {cit.relevance_to_claim}
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
