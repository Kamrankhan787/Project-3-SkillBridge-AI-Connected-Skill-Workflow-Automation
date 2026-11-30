"""
Tests for Evidence Grounding & Traceable Citations.
"""
from app.documents.evidence import evidence_tracker


def test_evidence_for_ledger_rows(sample_ledger_rows):
    bundle = evidence_tracker.generate_evidence_for_ledger(
        source_name="DEMO-ledger-March.csv",
        source_file_id="mock-ledger-march-001",
        structured_rows=sample_ledger_rows,
    )

    assert bundle.source_document_name == "DEMO-ledger-March.csv"
    assert len(bundle.citations) == 3
    assert "Row 1 (TXN-001)" in bundle.citations[0].location_label
    assert "Consulting Income" in bundle.citations[0].excerpt
    assert bundle.grounded_ratio == 1.0


def test_evidence_for_text_content(sample_biology_text):
    bundle = evidence_tracker.generate_evidence_for_text(
        source_name="Biology Notes.md",
        source_file_id="bio-doc-01",
        source_mime="text/markdown",
        content_text=sample_biology_text,
        key_terms_or_metrics=["Glycolysis", "Krebs Cycle", "ATP Synthase"],
    )

    assert len(bundle.citations) >= 2
    for cit in bundle.citations:
        assert cit.source_document_name == "Biology Notes.md"
        assert "Lines" in cit.location_label
        assert len(cit.excerpt) > 10
