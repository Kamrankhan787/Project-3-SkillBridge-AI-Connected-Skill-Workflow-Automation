"""
SkillBridge AI - Result Validation Engine
Validates output against Project 1 formatting contracts and Project 3 accounting standards.
"""
import re
from typing import List, Dict, Any, Optional
from decimal import Decimal
from pydantic import BaseModel, Field

logger = logging = __import__("logging").getLogger("skillbridge.services.validator")


class ValidationResult(BaseModel):
    is_valid: bool
    skill_name: str
    errors: List[str] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)
    score: float = 1.0


class ResultValidator:
    """
    Validates generated results against structural rules and financial accuracy standards.
    """

    def validate_study_notes(self, content_markdown: str) -> ValidationResult:
        errors = []
        warnings = []

        # 1. Check title heading
        if not re.search(r'^#\s+.+', content_markdown, re.MULTILINE):
            errors.append("Missing top-level H1 title heading (# Subject: Topic).")

        # 2. Check topic headings
        topic_headings = re.findall(r'^##\s+(?!Active Recall)(.+)', content_markdown, re.MULTILINE)
        if not topic_headings:
            errors.append("No topic headings (## Topic Heading) found.")

        # 3. Check Key Terms lists
        key_terms = re.findall(r'-\s+\*\*([^*]+)\*\*:\s*(.+)', content_markdown)
        if not key_terms:
            errors.append("No bold key terms formatted as '- **Term**: Definition' found.")
        elif len(key_terms) < 2:
            warnings.append(f"Only {len(key_terms)} key term(s) identified.")

        # 4. STRICT CONSTRAINT: Exactly three review questions under ## Active Recall & Review Questions
        review_sec_match = re.search(
            r'##\s+Active Recall & Review Questions\s*\n(.*?)(?:\Z|##)',
            content_markdown,
            re.DOTALL | re.IGNORECASE
        )

        if not review_sec_match:
            errors.append("Missing required '## Active Recall & Review Questions' section.")
            question_count = 0
        else:
            review_text = review_sec_match.group(1).strip()
            # Extract numbered questions
            questions = re.findall(r'^\s*([0-9]+)[\.\)]\s*(.+)', review_text, re.MULTILINE)
            question_count = len(questions)

            if question_count != 3:
                errors.append(
                    f"Strict constraint violated: Expected EXACTLY THREE (3) review questions, but found {question_count}."
                )

            # Check if answers were inadvertently appended
            for num, q_text in questions:
                if re.search(r'\b(?:Answer|Ans|A:)\s*:', q_text, re.IGNORECASE):
                    warnings.append(f"Question {num} appears to contain an immediate answer; questions should be blank for active retrieval.")

        # 5. Check for conversational fluff / preambles
        first_line = content_markdown.strip().splitlines()[0] if content_markdown.strip() else ""
        if any(fluff in first_line.lower() for fluff in ["here are your", "sure, here", "below is", "certainly"]):
            warnings.append("Output contains conversational preamble; should start directly with title.")

        is_valid = len(errors) == 0
        score = 1.0 if is_valid else max(0.0, 1.0 - (len(errors) * 0.3))

        return ValidationResult(
            is_valid=is_valid,
            skill_name="weekly-study-notes",
            errors=errors,
            warnings=warnings,
            score=round(score, 2),
        )

    def validate_financial_summary(
        self,
        content_markdown: str,
        expected_income: Optional[Decimal] = None,
        expected_expenses: Optional[Decimal] = None,
        expected_net: Optional[Decimal] = None,
    ) -> ValidationResult:
        errors = []
        warnings = []

        # 1. Title heading
        if not re.search(r'^#\s+Financial Summary:', content_markdown, re.MULTILINE):
            errors.append("Missing standard H1 title '# Financial Summary: [Entity] — [Period]'.")

        # 2. Executive Summary section
        if not re.search(r'##\s+Executive Summary', content_markdown, re.IGNORECASE):
            errors.append("Missing '## Executive Summary' section.")

        # 3. Key Financial Metrics table
        if not re.search(r'##\s+Key Financial Metrics', content_markdown, re.IGNORECASE):
            errors.append("Missing '## Key Financial Metrics' table.")

        # 4. Calculation Basis section
        if not re.search(r'##\s+Traceable Calculation Basis', content_markdown, re.IGNORECASE):
            errors.append("Missing '## Traceable Calculation Basis' section.")

        # 5. Human-in-the-Loop verification checklist
        checklist_items = re.findall(r'-\s+\[\s*\]\s*(.+)', content_markdown)
        if not checklist_items:
            errors.append("Missing Human-in-the-Loop verification checklist ('- [ ] item').")

        # 6. Assistant Disclaimer
        if not re.search(r'reporting and analysis assistant|not a certified auditor|not a tax adviser', content_markdown, re.IGNORECASE):
            warnings.append("Missing standard assistant disclaimer regarding accounting and audit boundaries.")

        # 7. Exact Decimal calculation grounding check
        if expected_income is not None:
            if str(expected_income) not in content_markdown:
                errors.append(f"Reported income does not match deterministic calculation ({expected_income}).")
        if expected_expenses is not None:
            if str(expected_expenses) not in content_markdown:
                errors.append(f"Reported expenses do not match deterministic calculation ({expected_expenses}).")
        if expected_net is not None:
            if str(expected_net) not in content_markdown:
                errors.append(f"Reported net result does not match deterministic calculation ({expected_net}).")

        is_valid = len(errors) == 0
        score = 1.0 if is_valid else max(0.0, 1.0 - (len(errors) * 0.25))

        return ValidationResult(
            is_valid=is_valid,
            skill_name="financial-summary",
            errors=errors,
            warnings=warnings,
            score=round(score, 2),
        )


validator = ResultValidator()
