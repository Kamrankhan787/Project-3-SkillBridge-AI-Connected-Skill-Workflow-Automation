"""
Tests for End-to-End SkillBridge AI Workflows.
"""
from app.orchestration.workflow_engine import WorkflowEngine
from app.connectors.google_drive import MockDriveClient


def test_e2e_primary_study_notes_workflow():
    engine = WorkflowEngine()
    prompt = "Find this week's class notes in my Drive and make study notes from them."
    res = engine.execute_workflow(prompt)

    assert res.status == "success"
    assert res.skill_selected == "weekly-study-notes"
    assert res.source_document is not None
    assert "Biology" in res.source_document.name or "Notes" in res.source_document.name
    assert res.result_markdown is not None
    assert "## Active Recall & Review Questions" in res.result_markdown
    assert res.validation is not None
    assert res.validation.is_valid is True
    assert res.evidence is not None
    assert len(res.evidence.citations) > 0


def test_e2e_accountant_workflow():
    engine = WorkflowEngine()
    prompt = "Prepare this month's summary for DEMO Trading; the ledger is the file called DEMO-ledger-March in my Drive."
    res = engine.execute_workflow(prompt)

    assert res.status == "success"
    assert res.skill_selected == "financial-summary"
    assert res.source_document is not None
    assert "DEMO-ledger-March" in res.source_document.name
    assert res.result_markdown is not None
    assert "DEMO Trading — March" in res.result_markdown
    assert "Total Recognized Income" in res.result_markdown
    assert "## Human-in-the-Loop Verification Checklist" in res.result_markdown
    assert res.validation is not None
    assert res.validation.is_valid is True


def test_ambiguity_triggers_clarification():
    engine = WorkflowEngine()
    # Query with equal candidate matches (Draft A and Draft B)
    prompt = "Find Chemistry class notes in my Drive and make study notes from them."
    res = engine.execute_workflow(prompt)

    # When multiple note files exist in mock drive (Chemistry Draft A & Draft B),
    # the engine detects ambiguity and requests clarification instead of silently choosing one!
    assert res.status == "needs_clarification"
    assert len(res.candidate_documents) >= 2
    assert "select" in res.clarification_message.lower() or "multiple" in res.clarification_message.lower()

    # Follow up with user selection
    chosen_id = res.candidate_documents[0].id
    followup_res = engine.execute_workflow(
        prompt="Process this selected file",
        selected_file_id=chosen_id,
    )
    assert followup_res.status == "success"
    assert followup_res.source_document.id == chosen_id


def test_nonexistent_document_fails_gracefully():
    engine = WorkflowEngine()
    prompt = "Make study notes from the file called NonExistentSecretFile2099.docx in my Drive."
    res = engine.execute_workflow(prompt)

    assert res.status == "failed"
    assert "No files matching" in (res.clarification_message or "") or any("No files matching" in s.detail for s in res.steps)
