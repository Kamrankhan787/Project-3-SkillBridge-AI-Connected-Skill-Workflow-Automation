# Example Financial Summary Test Case

## Raw Input Ledger (CSV Snippet)
```csv
Date,Transaction_ID,Description,Category,Type,Amount,Currency
2026-03-01,TXN-101,Consulting Services - Client Alpha,Revenue,Credit,4500.00,USD
2026-03-05,TXN-102,Cloud Server Hosting - AWS,Infrastructure,Debit,320.50,USD
2026-03-12,TXN-103,Software Subscriptions - GitHub,Tooling,Debit,84.00,USD
2026-03-15,TXN-104,Advisory Retainer - Client Beta,Revenue,Credit,3200.00,USD
2026-03-18,TXN-105,Office Supplies,Office,Debit,145.25,USD
2026-03-28,TXN-106,Coworking Space Rent,Facilities,Debit,850.00,USD
```

## Formatted Output Expectation
```markdown
# Financial Summary: DEMO Trading — March 2026
*(Status: DRAFT — Pending User Verification | Source Currency: USD)*

## Executive Summary
During March 2026, DEMO Trading recorded total recognized revenue of USD 7,700.00 across 2 client invoices and total operating expenses of USD 1,399.75 across 4 operational disbursements. The net operational result for the period is a surplus of USD 6,300.25 across 6 processed transactions.

## Key Financial Metrics
| Metric | Amount (USD) | Notes & Basis |
| :--- | :--- | :--- |
| **Total Recognized Income** | 7,700.00 | 2 credit/income transaction(s) |
| **Total Operating Expenses** | 1,399.75 | 4 debit/expense transaction(s) |
| **Net Operational Result** | 6,300.25 | Total Income minus Total Expenses |
| **Transaction Count** | 6 | Total valid transactions processed |

## Category Breakdown
| Category | Inflow / Credit | Outflow / Debit | Net Impact |
| :--- | :--- | :--- | :--- |
| Facilities | 0.00 | 850.00 | -850.00 |
| Infrastructure | 0.00 | 320.50 | -320.50 |
| Office | 0.00 | 145.25 | -145.25 |
| Revenue | 7,700.00 | 0.00 | 7,700.00 |
| Tooling | 0.00 | 84.00 | -84.00 |

## Data Observations & Anomalies
- **Missing Fields**: None detected. All rows contain valid dates, descriptions, categories, and amounts.
- **Duplicate-Looking Entries**: None detected.
- **Inconsistent Amounts**: None detected. All transaction amounts are positive decimals.
- **Unsupported Assumptions**: All categories mapped directly from source ledger column `Category`.

## Traceable Calculation Basis
- **Income Formula**: `Sum(TXN-101: 4500.00, TXN-104: 3200.00) = 7700.00 USD`
- **Expense Formula**: `Sum(TXN-102: 320.50, TXN-103: 84.00, TXN-105: 145.25, TXN-106: 850.00) = 1399.75 USD`
- **Net Calculation**: `7700.00 - 1399.75 = 6300.25 USD`

## Human-in-the-Loop Verification Checklist
- [ ] Confirm reporting period (March 2026) covers all intended accounts.
- [ ] Verify that recurring transactions flagged as potential duplicates are legitimate.
- [ ] Confirm categorization of unclassified or ambiguous transactions.
- [ ] Verify currency match against bank statements.

---
> **Disclaimer**: SkillBridge AI is a reporting and analysis assistant, not a certified auditor, accountant, or tax adviser. Calculations are performed deterministically using exact decimal arithmetic from source document data. All figures should be verified before relying on them for official filings or tax submissions.
```
