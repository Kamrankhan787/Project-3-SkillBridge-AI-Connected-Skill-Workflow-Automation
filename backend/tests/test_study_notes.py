"""
Tests for Weekly Study Notes Skill & Strict Output Contracts.
"""
from app.skills.study_notes import study_notes_skill
from app.services.validator import validator


def test_study_notes_execution_and_format(sample_biology_text):
    result = study_notes_skill.execute(
        document_text=sample_biology_text,
        source_name="Biology 101 - Cell Respiration.md",
        source_file_id="bio-001",
        source_mime_type="text/markdown",
        user_intent="make study notes from this",
    )

    assert result.validation.is_valid is True
    assert result.validation.score >= 0.9

    # Assert exactly three review questions
    assert "## Active Recall & Review Questions" in result.formatted_notes_markdown
    import re
    questions = re.findall(r'^\s*([0-9]+)[\.\)]\s*(.+)', result.formatted_notes_markdown, re.MULTILINE)
    assert len(questions) == 3

    # Assert key terms present and bolded
    key_terms = re.findall(r'-\s+\*\*([^*]+)\*\*:\s*(.+)', result.formatted_notes_markdown)
    assert len(key_terms) >= 2


def test_validator_fails_when_question_count_not_three():
    invalid_notes = """# Chemistry 101: Organic Reactions

## Alkanes and Alkenes
- **Alkane**: Saturated hydrocarbon.
- **Alkene**: Unsaturated hydrocarbon containing double bonds.

## Active Recall & Review Questions
1. What defines an alkane?
2. How do alkenes react with halogens?
"""
    val = validator.validate_study_notes(invalid_notes)
    assert val.is_valid is False
    assert any("EXACTLY THREE (3)" in err for err in val.errors)


def test_validator_detects_preamble():
    notes_with_preamble = """Here are your formatted study notes:

# Chemistry 101: Organic Reactions

## Alkanes and Alkenes
- **Alkane**: Saturated hydrocarbon.
- **Alkene**: Unsaturated hydrocarbon.

## Active Recall & Review Questions
1. Question 1?
2. Question 2?
3. Question 3?
"""
    val = validator.validate_study_notes(notes_with_preamble)
    assert any("conversational preamble" in w for w in val.warnings)
