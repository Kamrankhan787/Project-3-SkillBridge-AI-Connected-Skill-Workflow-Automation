"""
SkillBridge AI - Deterministic Financial Ledger Calculations
Performs exact Decimal calculations, category aggregations, anomaly detection,
and audit trail generation for accounting workflows.
"""
from decimal import Decimal, InvalidOperation
from typing import List, Dict, Any, Optional, Tuple
from collections import defaultdict
import logging
from pydantic import BaseModel, Field

logger = logging.getLogger("skillbridge.services.calculations")


class LedgerAnomaly(BaseModel):
    anomaly_type: str  # "Missing Field", "Duplicate Entry", "Inconsistent Amount", "Unsupported Assumption"
    row_number: Optional[int] = None
    transaction_id: Optional[str] = None
    description: str
    severity: str = "warning"  # "warning" or "error"


class CategorySubtotal(BaseModel):
    category: str
    inflow: Decimal
    outflow: Decimal
    net: Decimal


class CalculationSummary(BaseModel):
    reporting_period: str
    entity_name: str
    currency: str
    total_income: Decimal
    total_expenses: Decimal
    net_result: Decimal
    transaction_count: int
    income_count: int
    expense_count: int
    category_breakdowns: List[CategorySubtotal]
    anomalies: List[LedgerAnomaly]
    income_item_ids: List[str]
    expense_item_ids: List[str]
    calculation_basis_text: str
    verification_checklist: List[str]

    class Config:
        arbitrary_types_allowed = True


def parse_decimal_amount(val: Any) -> Optional[Decimal]:
    """Safely converts string or number to exact Decimal."""
    if val is None:
        return None
    s = str(val).strip().replace("$", "").replace(",", "")
    if not s:
        return None
    try:
        return Decimal(s)
    except InvalidOperation:
        return None


class FinancialCalculationEngine:
    """
    Deterministic financial arithmetic engine using Decimal calculations exclusively.
    """

    def process_ledger(
        self,
        rows: List[Dict[str, Any]],
        reporting_period: Optional[str] = None,
        entity_name: Optional[str] = None
    ) -> CalculationSummary:
        if not rows:
            return CalculationSummary(
                reporting_period=reporting_period or "Unknown Period",
                entity_name=entity_name or "Unknown Entity",
                currency="USD",
                total_income=Decimal("0.00"),
                total_expenses=Decimal("0.00"),
                net_result=Decimal("0.00"),
                transaction_count=0,
                income_count=0,
                expense_count=0,
                category_breakdowns=[],
                anomalies=[LedgerAnomaly(
                    anomaly_type="Missing Field",
                    description="Ledger contains no transaction rows.",
                    severity="error"
                )],
                income_item_ids=[],
                expense_item_ids=[],
                calculation_basis_text="No transactions available to calculate.",
                verification_checklist=["Verify source ledger contains data."]
            )

        currencies_found = set()
        dates_found = []
        anomalies: List[LedgerAnomaly] = []
        seen_entries = {}

        total_income = Decimal("0.00")
        total_expenses = Decimal("0.00")
        income_item_ids = []
        expense_item_ids = []

        category_inflow = defaultdict(lambda: Decimal("0.00"))
        category_outflow = defaultdict(lambda: Decimal("0.00"))

        valid_tx_count = 0

        for idx, row in enumerate(rows, start=1):
            # Extract standard fields flexibly across various column casings
            txn_id = row.get("Transaction_ID") or row.get("id") or row.get("TxnID") or f"ROW-{idx}"
            date_val = row.get("Date") or row.get("date") or row.get("TxnDate")
            desc = row.get("Description") or row.get("description") or row.get("Memo") or ""
            cat = row.get("Category") or row.get("category") or "Unclassified"
            txn_type = (row.get("Type") or row.get("type") or "").strip().lower()
            amt_raw = row.get("Amount") or row.get("amount") or row.get("Total")
            curr = row.get("Currency") or row.get("currency") or "USD"

            if curr:
                currencies_found.add(curr.strip().upper())
            if date_val:
                dates_found.append(date_val.strip())

            # 1. Missing field detection
            missing = []
            if not date_val:
                missing.append("Date")
            if not desc:
                missing.append("Description")
            if not cat or cat.lower() == "unclassified":
                anomalies.append(LedgerAnomaly(
                    anomaly_type="Unsupported Assumption",
                    row_number=idx,
                    transaction_id=txn_id,
                    description=f"Transaction '{desc or txn_id}' is missing a specific category (assigned 'Unclassified').",
                    severity="warning"
                ))
            if amt_raw is None or str(amt_raw).strip() == "":
                missing.append("Amount")

            if missing:
                anomalies.append(LedgerAnomaly(
                    anomaly_type="Missing Field",
                    row_number=idx,
                    transaction_id=txn_id,
                    description=f"Row {idx} is missing mandatory field(s): {', '.join(missing)}.",
                    severity="warning"
                ))

            # 2. Amount parsing & Decimal conversion
            amt_dec = parse_decimal_amount(amt_raw)
            if amt_dec is None:
                anomalies.append(LedgerAnomaly(
                    anomaly_type="Inconsistent Amount",
                    row_number=idx,
                    transaction_id=txn_id,
                    description=f"Row {idx} contains non-numeric amount '{amt_raw}'. Skipped from totals.",
                    severity="error"
                ))
                continue

            # Check abnormal negative amounts in type-separated ledgers
            if amt_dec < 0 and txn_type in ["debit", "credit", "expense", "revenue", "income"]:
                anomalies.append(LedgerAnomaly(
                    anomaly_type="Inconsistent Amount",
                    row_number=idx,
                    transaction_id=txn_id,
                    description=f"Row {idx} has negative amount '{amt_dec}' within explicit '{txn_type}' column.",
                    severity="warning"
                ))
                amt_dec = abs(amt_dec)

            # 3. Duplicate detection
            entry_sig = (date_val, str(amt_dec), desc.lower())
            if entry_sig in seen_entries:
                prev_row = seen_entries[entry_sig]
                anomalies.append(LedgerAnomaly(
                    anomaly_type="Duplicate Entry",
                    row_number=idx,
                    transaction_id=txn_id,
                    description=f"Row {idx} shares identical date, amount ({amt_dec}), and description with row {prev_row}.",
                    severity="warning"
                ))
            else:
                seen_entries[entry_sig] = idx

            # 4. Classify income vs expense
            # Check type or category
            is_income = (
                txn_type in ["credit", "income", "revenue", "deposit"]
                or cat.lower() in ["revenue", "sales", "consulting", "client retainer", "income"]
            )
            is_expense = (
                txn_type in ["debit", "expense", "withdrawal", "disbursement"]
                or cat.lower() in ["facilities", "infrastructure", "office", "tooling", "utilities", "rent", "travel", "equipment", "professional fees"]
            )

            # If ambiguous, rely on positive/negative or debit/credit
            if not is_income and not is_expense:
                if txn_type == "credit":
                    is_income = True
                elif txn_type == "debit":
                    is_expense = True
                else:
                    is_expense = True
                    anomalies.append(LedgerAnomaly(
                        anomaly_type="Unsupported Assumption",
                        row_number=idx,
                        transaction_id=txn_id,
                        description=f"Row {idx} ('{desc}') could not be definitively classified; treated as operating expense.",
                        severity="warning"
                    ))

            if is_income:
                total_income += amt_dec
                category_inflow[cat] += amt_dec
                income_item_ids.append(f"{txn_id} ({amt_dec})")
            else:
                total_expenses += amt_dec
                category_outflow[cat] += amt_dec
                expense_item_ids.append(f"{txn_id} ({amt_dec})")

            valid_tx_count += 1

        net_result = total_income - total_expenses
        currency = list(currencies_found)[0] if len(currencies_found) == 1 else ("USD" if not currencies_found else "MULTI-CURRENCY")

        if len(currencies_found) > 1:
            anomalies.append(LedgerAnomaly(
                anomaly_type="Inconsistent Amount",
                description=f"Ledger contains multiple currencies: {', '.join(currencies_found)}. Totals combined under nominal values.",
                severity="warning"
            ))

        # Build category breakdowns
        all_categories = sorted(set(list(category_inflow.keys()) + list(category_outflow.keys())))
        category_breakdowns = []
        for c in all_categories:
            inf = category_inflow[c]
            outf = category_outflow[c]
            category_breakdowns.append(
                CategorySubtotal(
                    category=c,
                    inflow=inf,
                    outflow=outf,
                    net=inf - outf
                )
            )

        # Build period string if not explicitly given
        period_str = reporting_period
        if not period_str:
            if dates_found:
                period_str = f"{dates_found[0]} to {dates_found[-1]}"
            else:
                period_str = "Unspecified Reporting Period"

        # Traceable calculation basis
        calc_basis = (
            f"Income Formula: Sum({', '.join(income_item_ids) if income_item_ids else '0.00'}) = {total_income} {currency}\n"
            f"Expense Formula: Sum({', '.join(expense_item_ids) if expense_item_ids else '0.00'}) = {total_expenses} {currency}\n"
            f"Net Calculation: {total_income} - {total_expenses} = {net_result} {currency}"
        )

        # Verification checklist items
        checklist = [
            f"Confirm reporting period ({period_str}) covers all intended accounts and reconciles with bank statements.",
            "Verify all recurring transactions flagged as potential duplicates are legitimate separate charges.",
            "Confirm categorization of unclassified or inferred transactions with team leads.",
            f"Verify currency matches expected operating accounts ({currency}).",
        ]

        return CalculationSummary(
            reporting_period=period_str,
            entity_name=entity_name or "DEMO Trading",
            currency=currency,
            total_income=total_income,
            total_expenses=total_expenses,
            net_result=net_result,
            transaction_count=valid_tx_count,
            income_count=len(income_item_ids),
            expense_count=len(expense_item_ids),
            category_breakdowns=category_breakdowns,
            anomalies=anomalies,
            income_item_ids=income_item_ids,
            expense_item_ids=expense_item_ids,
            calculation_basis_text=calc_basis,
            verification_checklist=checklist,
        )


calculation_engine = FinancialCalculationEngine()
