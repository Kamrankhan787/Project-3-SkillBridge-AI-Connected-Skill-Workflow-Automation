'use client';

import React from 'react';
import { CheckCircle, AlertTriangle, ShieldAlert, Sparkles, Copy, Check } from 'lucide-react';

export default function ResultViewer({ result, validation, warnings }) {
  const [copied, setCopied] = React.useState(false);

  if (!result) return null;

  const handleCopy = () => {
    navigator.clipboard.writeText(result);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  // Convert basic markdown elements into HTML safely for rendering
  const renderFormattedMarkdown = (md) => {
    if (!md) return null;

    const lines = md.split('\n');
    const elements = [];
    let inTable = false;
    let tableRows = [];
    let tableKey = 0;

    const flushTable = () => {
      if (tableRows.length > 0) {
        const headerRow = tableRows[0];
        const bodyRows = tableRows.slice(2); // Skip separator row
        elements.push(
          <div key={`table-${tableKey++}`} style={{ overflowX: 'auto', margin: '1rem 0' }}>
            <table>
              <thead>
                <tr>
                  {headerRow.map((cell, cIdx) => (
                    <th key={cIdx}>{cell.trim()}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {bodyRows.map((row, rIdx) => (
                  <tr key={rIdx}>
                    {row.map((cell, cIdx) => (
                      <td key={cIdx}>{cell.trim()}</td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        );
        tableRows = [];
      }
      inTable = false;
    };

    lines.forEach((line, idx) => {
      const trimmed = line.trim();

      // Check table row
      if (trimmed.startsWith('|') && trimmed.endsWith('|')) {
        inTable = true;
        const cells = trimmed.split('|').slice(1, -1);
        tableRows.push(cells);
        return;
      } else if (inTable) {
        flushTable();
      }

      if (trimmed.startsWith('# ')) {
        elements.push(<h1 key={idx}>{trimmed.replace('# ', '')}</h1>);
      } else if (trimmed.startsWith('## ')) {
        elements.push(<h2 key={idx}>{trimmed.replace('## ', '')}</h2>);
      } else if (trimmed.startsWith('### ')) {
        elements.push(<h3 key={idx}>{trimmed.replace('### ', '')}</h3>);
      } else if (trimmed.startsWith('> ')) {
        elements.push(<blockquote key={idx}>{trimmed.replace('> ', '')}</blockquote>);
      } else if (trimmed.startsWith('- **') || trimmed.startsWith('* **')) {
        // Key term bold
        const termMatch = trimmed.match(/[-\*]\s+\*\*([^*]+)\*\*:\s*(.+)/);
        if (termMatch) {
          elements.push(
            <li key={idx} style={{ marginLeft: '1.25rem', marginBottom: '0.4rem' }}>
              <strong style={{ color: '#93c5fd' }}>{termMatch[1]}</strong>: {termMatch[2]}
            </li>
          );
        } else {
          elements.push(<li key={idx} style={{ marginLeft: '1.25rem' }}>{trimmed.replace(/^[-\*]\s+/, '')}</li>);
        }
      } else if (/^\d+\.\s+/.test(trimmed)) {
        elements.push(
          <li key={idx} style={{ marginLeft: '1.25rem', marginBottom: '0.4rem', listStyleType: 'decimal' }}>
            {trimmed.replace(/^\d+\.\s+/, '')}
          </li>
        );
      } else if (trimmed.startsWith('*(Status:')) {
        elements.push(
          <div key={idx} style={{ fontStyle: 'italic', color: '#94a3b8', fontSize: '0.85rem', marginBottom: '1rem' }}>
            {trimmed}
          </div>
        );
      } else if (trimmed === '---') {
        elements.push(<hr key={idx} style={{ borderColor: 'rgba(148, 163, 184, 0.2)', margin: '1.5rem 0' }} />);
      } else if (trimmed.length > 0) {
        elements.push(<p key={idx}>{trimmed}</p>);
      }
    });

    if (inTable) flushTable();
    return elements;
  };

  return (
    <div className="glass-panel" style={{ padding: '1.5rem', marginTop: '1.5rem' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem', flexWrap: 'wrap', gap: '0.5rem' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          <Sparkles size={18} color="#38bdf8" />
          <h2 style={{ fontSize: '1.1rem', fontWeight: 700, color: '#f8fafc' }}>Generated Result Output</h2>
          {validation && (
            <span className={validation.is_valid ? 'badge badge-live' : 'badge badge-mock'}>
              {validation.is_valid ? `Validated (${validation.score * 100}%)` : 'Structural Warning'}
            </span>
          )}
        </div>

        <button
          onClick={handleCopy}
          className="btn-secondary"
          style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', fontSize: '0.8rem' }}
        >
          {copied ? <Check size={14} color="#34d399" /> : <Copy size={14} />}
          <span>{copied ? 'Copied' : 'Copy Output'}</span>
        </button>
      </div>

      {warnings && warnings.length > 0 && (
        <div style={{ background: 'rgba(245, 158, 11, 0.1)', border: '1px solid rgba(245, 158, 11, 0.3)', borderRadius: '8px', padding: '0.75rem', marginBottom: '1rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', color: '#fbbf24', fontSize: '0.85rem', fontWeight: 600, marginBottom: '0.25rem' }}>
            <AlertTriangle size={15} />
            <span>Processing Observations & Warnings</span>
          </div>
          <ul style={{ paddingLeft: '1.25rem', fontSize: '0.8rem', color: '#cbd5e1' }}>
            {warnings.map((w, i) => (
              <li key={i}>{w}</li>
            ))}
          </ul>
        </div>
      )}

      <div className="markdown-body" style={{ background: 'rgba(15, 23, 42, 0.6)', padding: '1.25rem', borderRadius: '10px', border: '1px solid rgba(148, 163, 184, 0.15)' }}>
        {renderFormattedMarkdown(result)}
      </div>
    </div>
  );
}
