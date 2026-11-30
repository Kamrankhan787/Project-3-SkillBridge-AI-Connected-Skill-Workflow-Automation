# SkillBridge AI — Demonstration Walkthrough

This guide walks you through executing both primary user workflows in SkillBridge AI.

---

## Getting Started

1. Start both the backend and frontend services:
   ```powershell
   .\run.ps1 all
   ```
2. Navigate to [http://localhost:3000](http://localhost:3000) in your web browser.
3. The Google Drive connection badge will show **Offline Mock Drive Provider (Demo Mode)** (or Live Google Drive if you configured your OAuth credentials).

---

## Demonstration 1: Primary Study Notes Workflow

### The Request
Enter the following natural-language sentence into the prompt box (or click the **Primary Demo** chip):

```text
Find this week's class notes in my Drive and make study notes from them.
```

### What Happens Behind the Scenes:
1. **Intent Detection**: The router identifies the `weekly-study-notes` skill and temporal horizon `"this week"`.
2. **Drive Discovery**: Searches Drive for files containing `"class notes"` modified within the last 7 days. It selects `Biology 101 - Cell Respiration Class Notes.md`.
3. **Document Extraction**: Downloads content bytes and extracts 1,420 characters across 35 lines.
4. **Skill Execution**: Applies the Project 1 formatting rules to structure the raw text into distinct topic headings (`## Glycolysis`, `## Citric Acid Cycle`).
5. **Bold Key Terms**: Synthesizes vocabulary with bold terms and concise definitions (`- **Glycolysis**: Cytoplasmic anaerobic pathway...`).
6. **Active Recall Questions**: Validates **EXACTLY THREE (3)** review questions at the end without pre-populated answers.
7. **Evidence Grounding**: Attaches line citations (e.g. `Lines 5-9`, `Lines 14-18`) referencing where each term was extracted.

---

## Demonstration 2: Accountant Summary Workflow

### The Request
Enter the following natural-language sentence (or click the **Second Demo** chip):

```text
Prepare this month's summary for DEMO Trading; the ledger is the file called DEMO-ledger-March in my Drive.
```

### What Happens Behind the Scenes:
1. **Intent Detection**: Detects `financial-summary` skill, entity `"DEMO Trading"`, timeframe `"March 2026"`, and explicit filename `"DEMO-ledger-March"`.
2. **Drive Discovery**: Finds `DEMO-ledger-March.csv` in connected Drive files.
3. **Deterministic Calculation**:
   - Parses 10 transaction records into exact Python `Decimal` values.
   - Calculates Total Recognized Income: **USD 9,800.00** (3 credit transactions).
   - Calculates Total Operating Expenses: **USD 2,569.75** (7 debit disbursements).
   - Calculates Net Operational Result: **USD +7,230.25** (Surplus).
   - Performs category breakdowns across Facilities, Infrastructure, Revenue, Tooling, Utilities, and Equipment.
4. **Anomaly Scanning**: Scans for duplicates, missing fields, or negative amounts.
5. **Traceable Basis**: Outputs exact transaction sum formulas:
   `Sum(TXN-101 (4500.00), TXN-105 (3200.00), TXN-109 (2100.00)) = 9800.00 USD`.
6. **Human-in-the-Loop Checklist**: Displays interactive checkboxes for the user to confirm accounts, check duplicate items, and complete sign-off.
7. **Status Label**: Explicitly flags output as `Status: DRAFT` with a non-autonomous accountant disclaimer.

---

## Demonstration 3: Disambiguation & Candidate Selection

### The Request
Enter the following prompt (or click the **Ambiguity Demo** chip):

```text
Find Chemistry class notes in my Drive and make study notes from them.
```

### What Happens:
1. The search discovers two equally plausible documents:
   - `Chemistry 101 - Organic Reactions Notes (Draft A).md`
   - `Chemistry 101 - Organic Reactions Notes (Draft B).md`
2. Rather than guessing silently, SkillBridge AI pauses and displays a **Clarification Needed** panel showing both candidate files with their IDs, formats, and modification dates.
3. Click **Process This File** on Draft A or Draft B.
4. The workflow resumes with the chosen document, extracting content, generating structured notes, and validating the output.
