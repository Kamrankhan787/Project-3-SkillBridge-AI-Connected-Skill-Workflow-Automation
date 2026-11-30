'use client';

import React, { useState, useEffect } from 'react';
import { Sparkles, ArrowRight, BookOpen, Calculator, Search, HelpCircle, AlertCircle, RefreshCw } from 'lucide-react';
import DriveStatusBadge from '../components/DriveStatusBadge';
import WorkflowTracker from '../components/WorkflowTracker';
import ResultViewer from '../components/ResultViewer';
import VerificationChecklist from '../components/VerificationChecklist';
import EvidenceViewer from '../components/EvidenceViewer';
import DisambiguationModal from '../components/DisambiguationModal';
import { fetchDriveStatus, executeWorkflow } from '../lib/api';

const EXAMPLE_PROMPTS = [
  {
    title: "Primary Demo: Weekly Study Notes",
    prompt: "Find this week's class notes in my Drive and make study notes from them.",
    icon: <BookOpen size={16} color="#60a5fa" />,
    badge: "Study Notes Skill",
  },
  {
    title: "Second Demo: Accounting Summary",
    prompt: "Prepare this month's summary for DEMO Trading; the ledger is the file called DEMO-ledger-March in my Drive.",
    icon: <Calculator size={16} color="#34d399" />,
    badge: "Financial Summary Skill",
  },
  {
    title: "Ambiguity Disambiguation Demo",
    prompt: "Find Chemistry class notes in my Drive and make study notes from them.",
    icon: <HelpCircle size={16} color="#fbbf24" />,
    badge: "Disambiguation Test",
  },
];

export default function HomePage() {
  const [promptText, setPromptText] = useState('');
  const [loading, setLoading] = useState(false);
  const [driveStatus, setDriveStatus] = useState(null);
  const [workflowResult, setWorkflowResult] = useState(null);
  const [errorMessage, setErrorMessage] = useState(null);

  const loadStatus = async () => {
    try {
      const data = await fetchDriveStatus();
      setDriveStatus(data);
    } catch (e) {
      console.warn("Could not query Drive status:", e);
    }
  };

  useEffect(() => {
    loadStatus();
  }, []);

  const handleRunWorkflow = async (customPrompt = null, selectedFileId = null) => {
    const textToRun = customPrompt || promptText;
    if (!textToRun.trim() && !selectedFileId) return;

    setLoading(true);
    setErrorMessage(null);

    try {
      const res = await executeWorkflow(textToRun, selectedFileId);
      setWorkflowResult(res);
      if (res.status === 'failed') {
        setErrorMessage(res.clarification_message || 'Workflow execution was unsuccessful.');
      }
    } catch (err) {
      setErrorMessage(err.message || 'Workflow failed to execute.');
    } finally {
      setLoading(false);
    }
  };

  const handleSelectAmbiguousCandidate = (candidateId) => {
    handleRunWorkflow(promptText, candidateId);
  };

  return (
    <main className="container">
      {/* Header */}
      <header style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '2rem', flexWrap: 'wrap', gap: '1rem', borderBottom: '1px solid rgba(148, 163, 184, 0.15)', paddingBottom: '1.25rem' }}>
        <div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem', marginBottom: '0.25rem' }}>
            <span style={{ fontSize: '1.6rem' }}>⚡</span>
            <h1 style={{ fontSize: '1.75rem', fontWeight: 800, background: 'linear-gradient(135deg, #ffffff, #93c5fd)', WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent' }}>
              SkillBridge AI
            </h1>
          </div>
          <p style={{ color: 'var(--text-muted)', fontSize: '0.875rem' }}>
            Connected Skill Workflow Automation &middot; Live Google Drive Document Intelligence
          </p>
        </div>

        <DriveStatusBadge status={driveStatus} onRefresh={loadStatus} />
      </header>

      {/* Hero / Prompt Input Panel */}
      <section className="glass-panel" style={{ padding: '1.75rem', marginBottom: '1.75rem' }}>
        <label htmlFor="prompt-input" style={{ display: 'block', fontSize: '0.95rem', fontWeight: 600, color: 'var(--text-sub)', marginBottom: '0.75rem' }}>
          Enter One Natural-Language Sentence:
        </label>

        <div style={{ display: 'flex', gap: '0.75rem', flexWrap: 'wrap' }}>
          <input
            id="prompt-input"
            type="text"
            value={promptText}
            onChange={(e) => setPromptText(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && handleRunWorkflow()}
            placeholder="e.g. Find this week's class notes in my Drive and make study notes from them..."
            style={{
              flex: 1,
              minWidth: '280px',
              background: 'rgba(15, 23, 42, 0.8)',
              border: '1px solid rgba(148, 163, 184, 0.2)',
              borderRadius: '10px',
              padding: '0.85rem 1.15rem',
              color: '#ffffff',
              fontSize: '0.95rem',
              outline: 'none',
              transition: 'border-color 0.2s',
            }}
          />
          <button
            onClick={() => handleRunWorkflow()}
            disabled={loading || !promptText.trim()}
            className="btn-primary"
            style={{ whiteSpace: 'nowrap' }}
          >
            {loading ? (
              <>
                <RefreshCw size={16} className="animate-spin" />
                <span>Orchestrating...</span>
              </>
            ) : (
              <>
                <span>Run Workflow</span>
                <ArrowRight size={16} />
              </>
            )}
          </button>
        </div>

        {/* Suggestion Chips */}
        <div style={{ marginTop: '1.25rem' }}>
          <div style={{ fontSize: '0.8rem', fontWeight: 600, color: '#94a3b8', marginBottom: '0.5rem', textTransform: 'uppercase', letterSpacing: '0.05em' }}>
            Interactive Demo Scenarios:
          </div>
          <div style={{ display: 'flex', gap: '0.6rem', flexWrap: 'wrap' }}>
            {EXAMPLE_PROMPTS.map((ex, idx) => (
              <button
                key={idx}
                onClick={() => {
                  setPromptText(ex.prompt);
                  handleRunWorkflow(ex.prompt);
                }}
                className="btn-secondary"
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: '0.5rem',
                  fontSize: '0.8rem',
                  padding: '0.5rem 0.85rem',
                  background: 'rgba(30, 41, 59, 0.8)',
                }}
              >
                {ex.icon}
                <span style={{ fontWeight: 600, color: '#f1f5f9' }}>{ex.title}</span>
                <span style={{ opacity: 0.6, fontSize: '0.75rem' }}>&bull; {ex.badge}</span>
              </button>
            ))}
          </div>
        </div>
      </section>

      {/* Error / Recovery Notice */}
      {errorMessage && (
        <div style={{ background: 'rgba(239, 68, 68, 0.1)', border: '1px solid rgba(239, 68, 68, 0.3)', borderRadius: '12px', padding: '1rem', marginBottom: '1.5rem', display: 'flex', alignItems: 'flex-start', gap: '0.75rem' }}>
          <AlertCircle size={20} color="#f87171" style={{ flexShrink: 0, marginTop: '2px' }} />
          <div>
            <div style={{ fontWeight: 600, color: '#fca5a5', fontSize: '0.9rem', marginBottom: '0.25rem' }}>
              Execution Notice
            </div>
            <div style={{ fontSize: '0.85rem', color: '#fecaca', lineHeight: 1.5 }}>
              {errorMessage}
            </div>
          </div>
        </div>
      )}

      {/* Workflow Step Tracker */}
      {workflowResult?.steps && <WorkflowTracker steps={workflowResult.steps} />}

      {/* Disambiguation Modal if multiple candidate documents */}
      {workflowResult?.status === 'needs_clarification' && workflowResult?.candidate_documents?.length > 0 && (
        <DisambiguationModal
          message={workflowResult.clarification_message}
          candidates={workflowResult.candidate_documents}
          onSelectCandidate={handleSelectAmbiguousCandidate}
        />
      )}

      {/* Main Results View */}
      {workflowResult?.result_markdown && (
        <>
          <ResultViewer
            result={workflowResult.result_markdown}
            validation={workflowResult.validation}
            warnings={workflowResult.warnings}
          />

          {/* Human in the loop checklist */}
          <VerificationChecklist markdownContent={workflowResult.result_markdown} />

          {/* Evidence Grounding */}
          <EvidenceViewer
            sourceDocument={workflowResult.source_document}
            evidence={workflowResult.evidence}
          />
        </>
      )}

      {/* Empty State when no workflow run yet */}
      {!workflowResult && !loading && (
        <div style={{ textAlign: 'center', padding: '3.5rem 1rem', color: '#94a3b8' }}>
          <div style={{ fontSize: '2.5rem', marginBottom: '0.75rem' }}>🎯</div>
          <h3 style={{ fontSize: '1.1rem', fontWeight: 600, color: '#cbd5e1', marginBottom: '0.5rem' }}>
            Ready for Natural-Language Automation
          </h3>
          <p style={{ maxWidth: '540px', margin: '0 auto', fontSize: '0.875rem', lineHeight: 1.6 }}>
            Click one of the interactive demo scenarios above or enter a custom request to discover Google Drive documents, invoke skills, and verify results.
          </p>
        </div>
      )}
    </main>
  );
}
