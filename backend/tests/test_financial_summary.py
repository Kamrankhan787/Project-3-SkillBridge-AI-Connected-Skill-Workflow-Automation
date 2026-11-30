"""
Tests for Financial Summary Skill & Human-in-the-Loop Reporting.
"""
from app.skills.financial_summary import financial_summary_skill
from app.services.validator import validator


def test_financial_summary_execution(sample_ledger_rows):
    res = financial_summary_skill.execute(
        structured_rows=sample_ledger_rows,
        raw_document_text="",
        source_name="DEMO-ledger-March.csv",
        source_file_id="mock-ledger-march-001",
        entity_name="DEMO Trading",
        reporting_period="March 2026",
    )

    md = res.formatted_summary_markdown

    assert res.validation.is_valid is True
    assert "DEMO Trading — March 2026" in md
    assert "Status: DRAFT" in md
    assert "Total Recognized Income" in md
    assert "4,500.00" in md
    assert "465.75" in md
    assert "4,034.25" in md
    assert "## Traceable Calculation Basis" in md
    assert "## Human-in-the-Loop Verification Checklist" in md
    assert "- [ ]" in md
    assert "Disclaimer" in md


def test_validator_fails_if_reported_totals_mismatch():
    invalid_md = """# Financial Summary: Acme — April 2026
*(Status: DRAFT)*

## Executive Summary
Acme had a good month.

## Key Financial Metrics
| Metric | Amount |
| Total Recognized Income | 9,999.00 |

## Traceable Calculation Basis
Calculated from ledger.

## Human-in-the-Loop Verification Checklist
- [ ] Check values
"""
    val = validator.validate_financial_summary(
        content_markdown=invalid_md,
        expected_income=__import__("decimal").Decimal("5000.00"),
    )
    assert val.is_valid is False
    assert any("does not match deterministic calculation" in err for err in val.errors)
