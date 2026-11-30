---
name: financial-summary
description: >-
  Processes financial ledgers and transaction records into structured, audit-ready monthly financial summaries.
  Calculates income, expenses, and net results deterministically using exact-decimal arithmetic.
  Use when the user asks for "prepare this month's summary", "this month's summary", "monthly summary", "financial summary", "accounting summary", "ledger summary",
  or asks to summarize ledger transactions for an entity or month.
  Do NOT use for general study notes, tax advice, or payment execution.
---

# Financial Summary AI Skill

Transforms structured or tabular financial transaction ledgers into clear, factual, and verifiable monthly financial summaries with traceable calculations, anomaly detection, and human verification checklists.

## Output Structure

Always structure the generated financial summary according to the following layout:

```markdown
# Financial Summary: [Entity Name] — [Reporting Period]
*(Status: DRAFT — Pending User Verification | Source Currency: [CURRENCY])*

## Executive Summary
[Concise plain-English paragraph summarizing total income, total expenses, net outcome, and overall activity volume for the period.]

## Key Financial Metrics
| Metric | Amount ([CURRENCY]) | Notes & Basis |
| :--- | :--- | :--- |
| **Total Recognized Income** | [Income Total] | [Count] credit/income transaction(s) |
| **Total Operating Expenses** | [Expense Total] | [Count] debit/expense transaction(s) |
| **Net Operational Result** | [Net Amount] | Total Income minus Total Expenses |
| **Transaction Count** | [Count] | Total valid transactions processed |

## Category Breakdown
| Category | Inflow / Credit | Outflow / Debit | Net Impact |
| :--- | :--- | :--- | :--- |
| [Category 1] | [Amount] | [Amount] | [Amount] |
| ... | ... | ... | ... |

## Data Observations & Anomalies
[List of any data issues found, or explicit note that none were detected]:
- **Missing Fields**: [Details of records missing date, category, or description]
- **Duplicate-Looking Entries**: [Records sharing identical timestamp, amount, and description]
- **Inconsistent Amounts**: [Abnormal negative values, zero amounts, or non-numeric tokens]
- **Unsupported Assumptions**: [Categories or classifications that required inference]

## Traceable Calculation Basis
- **Income Formula**: `Sum([List of Income item IDs or Row #s]) = [Total]`
- **Expense Formula**: `Sum([List of Expense item IDs or Row #s]) = [Total]`
- **Net Calculation**: `Income ([Total]) - Expenses ([Total]) = [Net]`

## Human-in-the-Loop Verification Checklist
- [ ] Confirm reporting period ([Period]) covers all intended accounts.
- [ ] Verify that recurring transactions flagged as potential duplicates are legitimate.
- [ ] Confirm categorization of unclassified or ambiguous transactions.
- [ ] Verify currency match against bank statements.

---
> **Disclaimer**: SkillBridge AI is a reporting and analysis assistant, not a certified auditor, accountant, or tax adviser. Calculations are performed deterministically using exact decimal arithmetic from source document data. All figures should be verified before relying on them for official filings or tax submissions.
```

---

## Strict Financial Principles

1. **Deterministic Arithmetic Only**:
   - Never approximate or estimate monetary values with floating-point calculations. All subtotals and totals must use exact-decimal calculations.
2. **Never Fabricate Facts**:
   - Never invent missing transactions, dates, currencies, balances, or customer names.
   - If a ledger does not specify currency, mark as `[Unspecified Currency]` and flag for verification.
3. **Distinguish Financial Types**:
   - Differentiate revenue from customer payments, operating expenses from capital expenditures, and equity/transfers where indicated.
4. **Read-Only Non-Executing**:
   - Never initiate, simulate, or imply ability to execute payments or modify ledger source records.
