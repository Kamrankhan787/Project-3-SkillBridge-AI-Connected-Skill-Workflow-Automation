# SkillBridge AI — Connected Skill Workflow Automation

[![Python 3.10+](https://img.shields.io/badge/python-3.10%20%7C%203.14-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-009688.svg)](https://fastapi.tiangolo.com)
[![Next.js 14](https://img.shields.io/badge/Next.js-14.2-black.svg)](https://nextjs.org)
[![Google Drive API v3](https://img.shields.io/badge/Google%20Drive-Read--Only-4285F4.svg)](https://developers.google.com/drive)
[![Tests Passing](https://img.shields.io/badge/tests-27%2F27%20passing-brightgreen.svg)](docs/testing.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

**SkillBridge AI** connects natural-language user requests, authorized Google Drive document intelligence, and reusable, version-controlled AI skills into an automated, source-grounded workflow.

A user enters one ordinary English sentence. The application interprets the request, retrieves the matching document from authorized Google Drive data using strictly read-only permissions, routes execution to the appropriate skill, enforces strict structural contracts, calculates financial figures using exact Decimal arithmetic, and presents a finished response backed by traceable evidence and human-in-the-loop verification checklists.

---

## 1. Core Workflow Pipeline

```text
Natural-Language Request ──> Intent Detection ──> Skill Selection ──> Read-Only Drive Connector
                                                                             │
Final Result with Evidence <── Verification <── Validation <── Skill Engine <── Document Extraction
```

```mermaid
graph LR
    NL[User Prompt] --> IR[Intent Router]
    IR --> SR[Skill Registry]
    IR --> DD[Discovery & Disambiguation]
    DD --> GC[Google Drive Connector]
    GC --> DE[Document Extractor]
    DE --> SE[Skill Execution Engine]
    SR --> SE
    SE --> VT[Validator & Evidence]
    VT --> UI[Next.js Interactive UI]
```

---

## 2. Supported Demonstrations

### Primary Demonstration: Weekly Study Notes
- **User Prompt**: `"Find this week's class notes in my Drive and make study notes from them."`
- **Behavior**:
  - Detects `weekly-study-notes` intent and `"this week"` recency filter.
  - Discovers class notes modified in the authorized Drive account.
  - Extracts readable text from Google Docs, Markdown, or text files.
  - Enforces the Project 1 formatting contract: topic headings, bold key terms (`- **Term**: Definition`), and **EXACTLY THREE (3)** active recall review questions without answers.
  - Cites specific line excerpts grounding each synthesized concept.

### Second Demonstration: Accountant Summary Workflow
- **User Prompt**: `"Prepare this month's summary for DEMO Trading; the ledger is the file called DEMO-ledger-March in my Drive."`
- **Behavior**:
  - Detects `financial-summary` intent, entity `"DEMO Trading"`, and explicit filename `"DEMO-ledger-March"`.
  - Reads ledger data without modifying or altering source files.
  - Performs all calculations using exact Python `Decimal` arithmetic (Total Income: USD 9,800.00, Operating Expenses: USD 2,569.75, Net Surplus: USD +7,230.25).
  - Categorizes transactions across Facilities, Infrastructure, Revenue, Tooling, Utilities, and Equipment.
  - Scans for data anomalies (duplicate rows, missing fields, or abnormal negative values).
  - Outlines exact mathematical formulas and transaction row citations.
  - Displays an explicit **Human-in-the-Loop Verification Checklist** with draft sign-off.
  - **Disclaimer**: Operates strictly as a reporting and analysis assistant, not a tax adviser, auditor, or autonomous accountant.

### Document Disambiguation Demonstration
- **User Prompt**: `"Find Chemistry class notes in my Drive and make study notes from them."`
- **Behavior**:
  - When multiple equally plausible documents are found (e.g. Draft A vs Draft B), SkillBridge AI **never silently picks an unrelated document**.
  - Pauses execution and renders candidate cards with file metadata, allowing the user to select the correct document to proceed.

---

## 3. Architecture & Modular Structure

```text
skillbridge-ai/
├── README.md                           # Master documentation
├── .env.example                        # Configuration template
├── pyproject.toml                      # Python package & pytest configuration
├── run.ps1                             # Windows 11 PowerShell automation runner
├── backend/
│   ├── app/
│   │   ├── main.py                     # FastAPI application entrypoint & middleware
│   │   ├── config.py                   # Pydantic Settings configuration
│   │   ├── api/
│   │   │   ├── routes.py               # REST endpoints (health, OAuth, drive, workflows)
│   │   │   └── schemas.py              # Pydantic API validation schemas
│   │   ├── orchestration/
│   │   │   ├── intent_router.py        # Natural-language intent parser & entity extractor
│   │   │   ├── workflow_engine.py      # End-to-end workflow pipeline coordinator
│   │   │   └── skill_registry.py       # SKILL.md dynamic discovery & loader
│   │   ├── connectors/
│   │   │   └── google_drive.py         # Read-only Drive client & offline Mock provider
│   │   ├── documents/
│   │   │   ├── discovery.py            # Document ranking & disambiguation engine
│   │   │   ├── extractor.py            # Multi-format content extractor (Docs, CSV, PDF, MD)
│   │   │   └── evidence.py             # Factual grounding & line/row citation tracker
│   │   ├── skills/
│   │   │   ├── study_notes.py          # Weekly Study Notes skill executor
│   │   │   └── financial_summary.py    # Financial Summary skill executor
│   │   ├── services/
│   │   │   ├── llm_provider.py         # LLM provider abstraction & injection guard
│   │   │   ├── validator.py            # Structural validator & rule enforcement
│   │   │   └── calculations.py         # Deterministic exact-decimal arithmetic engine
│   │   └── security/
│   │       ├── oauth.py                # OAuth 2.0 flow, CSRF state, and cookie signing
│   │       └── redaction.py            # Secret masking & log sanitizer
│   └── tests/
│       ├── conftest.py                 # Pytest fixtures and sample data
│       ├── test_intent_router.py       # Intent classification & entity parsing tests
│       ├── test_skill_registry.py      # SKILL.md frontmatter & trigger matching tests
│       ├── test_study_notes.py         # Study notes formatting & 3-question constraint tests
│       ├── test_financial_summary.py   # Accounting summary & checklist tests
│       ├── test_calculations.py        # Exact Decimal arithmetic & anomaly tests
│       ├── test_evidence.py            # Grounding & citation anchor tests
│       ├── test_security.py            # Scope enforcement & prompt injection tests
│       └── test_workflow.py            # End-to-end primary, secondary, and ambiguity tests
├── skills/
│   ├── weekly-study-notes/
│   │   ├── SKILL.md                    # Project 1 reusable study notes contract
│   │   └── examples/sample-notes.md    # Sample study notes output
│   └── financial-summary/
│       ├── SKILL.md                    # Project 3 reusable financial summary contract
│       └── examples/sample-summary.md  # Sample accounting summary output
├── frontend/
│   ├── package.json                    # Next.js 14 & React 18 configuration
│   ├── app/
│   │   ├── layout.js                   # Application root shell & metadata
│   │   ├── page.js                     # Main interactive page
│   │   └── globals.css                 # Slate/dark mode styling system
│   ├── components/
│   │   ├── DriveStatusBadge.js         # Connection status & OAuth action button
│   │   ├── WorkflowTracker.js          # Step-by-step pipeline tracker
│   │   ├── ResultViewer.js             # Formatted markdown renderer
│   │   ├── VerificationChecklist.js    # Interactive human-in-the-loop sign-off
│   │   ├── EvidenceViewer.js           # Source document & citation cards
│   │   └── DisambiguationModal.js      # Ambiguity resolution modal
│   └── lib/api.js                      # Backend API client
├── docs/
│   ├── architecture.md                 # Detailed architecture & Mermaid diagrams
│   ├── setup-google-drive.md           # Step-by-step Google Cloud OAuth configuration
│   ├── security.md                     # Security controls, redaction, & injection defense
│   ├── testing.md                      # Test suite documentation & coverage
│   └── demo-walkthrough.md             # Complete step-by-step user walkthrough
└── examples/
    ├── demo-ledger.csv                 # Fictional demonstration accounting ledger
    └── sample-class-notes.md           # Sample Biology 101 lecture notes
```

---

## 4. Quick Start (Windows 11)

SkillBridge AI runs locally on Windows 11 with Python 3.10+ and Node.js 18+. No Docker or WSL2 required.

### Step 1: Clone and Set Up
```powershell
# Set up Python virtual environment and npm dependencies
.\run.ps1 setup
```

### Step 2: Run Automated Tests
```powershell
# Run the complete test suite (27 passing tests)
.\run.ps1 test
```

### Step 3: Launch Full Application
```powershell
# Starts the FastAPI backend (port 8000) and Next.js frontend (port 3000)
.\run.ps1 all
```

Open [http://localhost:3000](http://localhost:3000) in your browser.

---

## 5. Google Drive Integration: Live vs. Offline Mock

SkillBridge AI includes an intelligent **Dual-Mode Drive Provider**:

1. **Offline Mock Provider (Zero Setup Required)**:
   - When no Google OAuth credentials are configured in `.env`, SkillBridge AI immediately runs in offline demo mode using sample files in `examples/`.
   - Allows full verification of intent routing, document discovery, ambiguity handling, and skill execution without requiring Google Cloud setup.
2. **Live Google Drive Connection**:
   - To connect your real Google Drive, follow the [Google Drive Setup Guide](docs/setup-google-drive.md) to obtain client credentials.
   - Set `GOOGLE_CLIENT_ID` and `GOOGLE_CLIENT_SECRET` in `.env`.
   - Click **Connect Google Account** in the web interface to grant strictly read-only access.

---

## 6. Security & Privacy Highlights

- **Strictly Read-Only Scope**: Only requests `https://www.googleapis.com/auth/drive.readonly`. Mutating API calls are structurally impossible in the connector.
- **Prompt Injection Defense**: Document text is treated as untrusted data, encapsulated within `<untrusted_document_data>` boundaries, and sanitized against instruction override attempts.
- **Secret Redaction**: Google tokens, Bearer headers, and API keys are automatically masked in all log outputs and error responses.
- **CSRF & Tamper Protection**: OAuth state uses cryptographically signed timed tokens, and sessions are stored in HTTP-only tamper-evident cookies.

---

## 7. Automated Testing Status

The automated test suite covers unit logic, security constraints, and full end-to-end workflows:

```powershell
pytest backend/tests -v
```

```text
backend/tests/test_calculations.py::test_decimal_parser PASSED
backend/tests/test_calculations.py::test_exact_decimal_arithmetic PASSED
backend/tests/test_calculations.py::test_standard_sample_ledger_totals PASSED
backend/tests/test_calculations.py::test_anomaly_detection_duplicates_and_missing_fields PASSED
backend/tests/test_evidence.py::test_evidence_for_ledger_rows PASSED
backend/tests/test_evidence.py::test_evidence_for_text_content PASSED
backend/tests/test_financial_summary.py::test_financial_summary_execution PASSED
backend/tests/test_financial_summary.py::test_validator_fails_if_reported_totals_mismatch PASSED
backend/tests/test_intent_router.py::test_primary_study_notes_intent PASSED
backend/tests/test_intent_router.py::test_accountant_workflow_intent PASSED
backend/tests/test_intent_router.py::test_explicit_filename_variants PASSED
backend/tests/test_intent_router.py::test_unsupported_request_rejection PASSED
backend/tests/test_security.py::test_strictly_readonly_scope_enforcement PASSED
backend/tests/test_security.py::test_csrf_state_token_verification PASSED
backend/tests/test_security.py::test_session_cookie_serialization PASSED
backend/tests/test_security.py::test_secret_redaction PASSED
backend/tests/test_security.py::test_prompt_injection_embedded_in_document PASSED
backend/tests/test_skill_registry.py::test_registry_discovers_skills PASSED
backend/tests/test_skill_registry.py::test_registry_parses_frontmatter PASSED
backend/tests/test_skill_registry.py::test_registry_trigger_matching PASSED
backend/tests/test_study_notes.py::test_study_notes_execution_and_format PASSED
backend/tests/test_study_notes.py::test_validator_fails_when_question_count_not_three PASSED
backend/tests/test_study_notes.py::test_validator_detects_preamble PASSED
backend/tests/test_workflow.py::test_e2e_primary_study_notes_workflow PASSED
backend/tests/test_workflow.py::test_e2e_accountant_workflow PASSED
backend/tests/test_workflow.py::test_ambiguity_triggers_clarification PASSED
backend/tests/test_workflow.py::test_nonexistent_document_fails_gracefully PASSED

======================== 27 passed in 0.26s ========================
```

---

## 8. Definition of Done Verification

- [x] One plain-English sentence launches the appropriate workflow.
- [x] Live Google Drive read-only connector and offline demo provider implemented.
- [x] Version-controlled skill registry discovers `SKILL.md` definitions.
- [x] Weekly Study Notes format conforms strictly to Project 1 (topic headings, bold key terms, exactly 3 review questions).
- [x] Financial summary uses exact Python `Decimal` calculations with traceable formula citations and anomaly scanning.
- [x] Output includes source document metadata and grounded line/row evidence anchors.
- [x] Ambiguous document matches trigger interactive human clarification instead of silent guessing.
- [x] Source documents remain strictly unmodified (read-only enforcement).
- [x] 27 automated tests passing across 8 test suites.
- [x] Next.js frontend and FastAPI backend verified and building locally without errors.
- [x] Windows 11 PowerShell automation runner `run.ps1` provided.
- [x] Complete documentation: architecture, OAuth setup, security, testing, and walkthrough guides.
- [x] Zero committed secrets, API keys, virtual environments, or `node_modules` (clean `.gitignore`).
