"""
SkillBridge AI - Financial Summary Skill Executor
Combines deterministic Decimal arithmetic with audit-ready reporting and verification checklists.
"""
import logging
from typing import Dict, Any, List, Optional
from decimal import Decimal
from pydantic import BaseModel, Field
from app.services.calculations import calculation_engine, CalculationSummary
from app.services.validator import validator, ValidationResult
from app.documents.evidence import evidence_tracker, EvidenceBundle

logger = logging.getLogger("skillbridge.skills.financial_summary")


class FinancialSummaryExecutionResult(BaseModel):
    skill_name: str = "financial-summary"
    formatted_summary_markdown: str
    calculation: CalculationSummary
    validation: ValidationResult
    evidence: EvidenceBundle
    source_document_name: str
    source_file_id: str
    warnings: List[str] = Field(default_factory=list)


class FinancialSummarySkill:
    """
    Executes the Financial Summary skill.
    Guarantees exact Decimal calculations and explicit human verification checklists.
    """

    def execute(
        self,
        structured_rows: Optional[List[Dict[str, Any]]],
        raw_document_text: str,
        source_name: str,
        source_file_id: str,
        entity_name: Optional[str] = "DEMO Trading",
        reporting_period: Optional[str] = None,
    ) -> FinancialSummaryExecutionResult:
        logger.info(f"Executing financial-summary on '{source_name}' ({len(structured_rows or [])} rows)")

        # 1. Deterministic Calculation
        calc_result = calculation_engine.process_ledger(
            rows=structured_rows or [],
            reporting_period=reporting_period,
            entity_name=entity_name or "DEMO Trading",
        )

        # 2. Render Markdown according to skill layout
        md_text = self._render_summary_markdown(calc_result, source_name)

        # 3. Validate against deterministic totals
        val_result = validator.validate_financial_summary(
            content_markdown=md_text,
            expected_income=calc_result.total_income,
            expected_expenses=calc_result.total_expenses,
            expected_net=calc_result.net_result,
        )

        # 4. Generate evidence from ledger rows
        evidence = evidence_tracker.generate_evidence_for_ledger(
            source_name=source_name,
            source_id=source_file_id,
            structured_rows=structured_rows or [],
        )

        # Combine calculation anomalies with validation warnings
        warnings = [a.description for a in calc_result.anomalies] + val_result.warnings

        return FinancialSummaryExecutionResult(
            formatted_summary_markdown=md_text,
            calculation=calc_result,
            validation=val_result,
            evidence=evidence,
            source_document_name=source_name,
            source_file_id=source_file_id,
            warnings=warnings,
        )

    def _render_summary_markdown(self, calc: CalculationSummary, source_name: str) -> str:
        curr = calc.currency
        surplus_or_deficit = "surplus" if calc.net_result >= 0 else "deficit"

        # Executive summary narrative
        exec_summary = (
            f"During {calc.reporting_period}, {calc.entity_name} recorded total recognized revenue of "
            f"{curr} {calc.total_income:,.2f} across {calc.income_count} recognized inflow transaction(s) and "
            f"total operating expenses of {curr} {calc.total_expenses:,.2f} across {calc.expense_count} operational disbursement(s). "
            f"The net operational result for the period is an operating {surplus_or_deficit} of {curr} {abs(calc.net_result):,.2f} "
            f"across {calc.transaction_count} processed transaction record(s) sourced from '{source_name}'."
        )

        # Category table
        cat_rows = []
        for cat in calc.category_breakdowns:
            cat_rows.append(f"| {cat.category} | {cat.inflow:,.2f} | {cat.outflow:,.2f} | {cat.net:,.2f} |")
        cat_table = "\n".join(cat_rows) if cat_rows else "| All Categories | 0.00 | 0.00 | 0.00 |"

        # Anomalies
        anomalies_lines = []
        if calc.anomalies:
            for anom in calc.anomalies:
                anomalies_lines.append(f"- **{anom.anomaly_type}**: {anom.description}")
        else:
            anomalies_lines.append("- **Missing Fields**: None detected. All rows contain valid timestamps, descriptions, categories, and amounts.")
            anomalies_lines.append("- **Duplicate-Looking Entries**: None detected.")
            anomalies_lines.append("- **Inconsistent Amounts**: None detected. All transaction amounts are positive decimals.")
            anomalies_lines.append("- **Unsupported Assumptions**: All categories mapped directly from source ledger column.")
        anomalies_text = "\n".join(anomalies_lines)

        # Verification checklist
        chk_lines = [f"- [ ] {item}" for item in calc.verification_checklist]
        checklist_text = "\n".join(chk_lines)

        template = f"""# Financial Summary: {calc.entity_name} — {calc.reporting_period}
*(Status: DRAFT — Pending User Verification | Source Currency: {curr})*

## Executive Summary
{exec_summary}

## Key Financial Metrics
| Metric | Amount ({curr}) | Notes & Basis |
| :--- | :--- | :--- |
| **Total Recognized Income** | {calc.total_income:,.2f} | {calc.income_count} credit/income transaction(s) |
| **Total Operating Expenses** | {calc.total_expenses:,.2f} | {calc.expense_count} debit/expense transaction(s) |
| **Net Operational Result** | {calc.net_result:,.2f} | Total Income minus Total Expenses |
| **Transaction Count** | {calc.transaction_count} | Total valid transactions processed |

## Category Breakdown
| Category | Inflow / Credit | Outflow / Debit | Net Impact |
| :--- | :--- | :--- | :--- |
{cat_table}

## Data Observations & Anomalies
{anomalies_text}

## Traceable Calculation Basis
- **Income Formula**: {calc.calculation_basis_text.splitlines()[0] if calc.calculation_basis_text else 'N/A'}
- **Expense Formula**: {calc.calculation_basis_text.splitlines()[1] if len(calc.calculation_basis_text.splitlines()) > 1 else 'N/A'}
- **Net Calculation**: {calc.calculation_basis_text.splitlines()[2] if len(calc.calculation_basis_text.splitlines()) > 2 else 'N/A'}

## Human-in-the-Loop Verification Checklist
{checklist_text}

---
> **Disclaimer**: SkillBridge AI is a reporting and analysis assistant, not a certified auditor, accountant, or tax adviser. Calculations are performed deterministically using exact decimal arithmetic from source document data. All figures should be verified before relying on them for official filings or tax submissions.
"""
        return template.strip()


financial_summary_skill = FinancialSummarySkill()
