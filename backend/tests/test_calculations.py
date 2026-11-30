"""
Tests for Deterministic Financial Decimal Calculations & Anomaly Detection.
"""
from decimal import Decimal
from app.services.calculations import calculation_engine, parse_decimal_amount


def test_decimal_parser():
    assert parse_decimal_amount("$1,250.75") == Decimal("1250.75")
    assert parse_decimal_amount("450.00") == Decimal("450.00")
    assert parse_decimal_amount("-84.20") == Decimal("-84.20")
    assert parse_decimal_amount("invalid") is None
    assert parse_decimal_amount(None) is None


def test_exact_decimal_arithmetic():
    rows = [
        {"Date": "2026-03-01", "Transaction_ID": "T1", "Description": "A", "Category": "Revenue", "Type": "Credit", "Amount": "0.10"},
        {"Date": "2026-03-02", "Transaction_ID": "T2", "Description": "B", "Category": "Revenue", "Type": "Credit", "Amount": "0.20"},
        {"Date": "2026-03-03", "Transaction_ID": "T3", "Description": "C", "Category": "Office", "Type": "Debit", "Amount": "0.05"},
    ]
    summary = calculation_engine.process_ledger(rows, reporting_period="March 2026", entity_name="DEMO Trading")

    # Exact decimal arithmetic: 0.10 + 0.20 = 0.30 (float would be 0.30000000000000004)
    assert summary.total_income == Decimal("0.30")
    assert summary.total_expenses == Decimal("0.05")
    assert summary.net_result == Decimal("0.25")
    assert summary.transaction_count == 3


def test_standard_sample_ledger_totals(sample_ledger_rows):
    summary = calculation_engine.process_ledger(
        sample_ledger_rows,
        reporting_period="March 2026",
        entity_name="DEMO Trading"
    )

    # 4500.00 income, (320.50 + 145.25 = 465.75) expenses, 4500 - 465.75 = 4034.25 net
    assert summary.total_income == Decimal("4500.00")
    assert summary.total_expenses == Decimal("465.75")
    assert summary.net_result == Decimal("4034.25")
    assert summary.currency == "USD"
    assert summary.income_count == 1
    assert summary.expense_count == 2


def test_anomaly_detection_duplicates_and_missing_fields():
    rows_with_anomalies = [
        # Normal
        {"Date": "2026-03-01", "Transaction_ID": "T1", "Description": "Consulting", "Category": "Revenue", "Type": "Credit", "Amount": "1000.00"},
        # Duplicate of T1
        {"Date": "2026-03-01", "Transaction_ID": "T2", "Description": "Consulting", "Category": "Revenue", "Type": "Credit", "Amount": "1000.00"},
        # Missing date and category
        {"Date": "", "Transaction_ID": "T3", "Description": "Unknown hardware", "Category": "", "Type": "Debit", "Amount": "250.00"},
        # Non-numeric amount
        {"Date": "2026-03-05", "Transaction_ID": "T4", "Description": "Bad amount", "Category": "Office", "Type": "Debit", "Amount": "N/A"},
    ]

    summary = calculation_engine.process_ledger(rows_with_anomalies)

    anomaly_types = [a.anomaly_type for a in summary.anomalies]
    assert "Duplicate Entry" in anomaly_types
    assert "Missing Field" in anomaly_types
    assert "Inconsistent Amount" in anomaly_types
