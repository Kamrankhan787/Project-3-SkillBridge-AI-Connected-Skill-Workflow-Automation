# SkillBridge AI — System Architecture

SkillBridge AI combines Google Drive read-only document intelligence with modular, reusable AI skills through an automated, source-grounded workflow.

## End-to-End Workflow

```mermaid
graph TD
    User([User English Prompt]) --> IntentRouter[Natural Language Intent Router]
    IntentRouter -->|Task & Temporal Horizon| SkillRegistry[Skill Registry]
    IntentRouter -->|Query / Filename| Discovery[Document Discovery & Disambiguation]

    Discovery -->|Query / Match| DriveClient[Google Drive Read-Only Connector]
    DriveClient -->|Download / Export| Extractor[Multi-Format Document Extractor]

    Discovery -->|Ambiguous Matches| Disambiguate[Human Clarification Pause]
    Disambiguate -->|User Selection| Extractor

    Extractor -->|Extracted Text / Structured Rows| SkillEngine[Skill Execution Engine]
    SkillRegistry -->|Skill Instructions| SkillEngine

    SkillEngine -->|Study Notes| NotesSkill[Weekly Study Notes Skill]
    SkillEngine -->|Accounting Ledger| FinSkill[Financial Summary Skill]

    FinSkill -->|Deterministic Decimal Arithmetic| CalcEngine[Decimal Calculation Engine]
    NotesSkill -->|3 Conceptual Questions| Formatter[Format Enforcer]

    SkillEngine --> Evidence[Evidence & Citation Grounding Tracker]
    SkillEngine --> Validator[Result Validator]

    Validator --> FinalPackage[Validated Draft with Evidence & Checklist]
    FinalPackage --> Frontend[Next.js Responsive UI]
```

---

## Architectural Components

### 1. Natural Language Intent Router (`backend/app/orchestration/intent_router.py`)
- Analyzes unstructured natural language prompts without requiring predefined command syntax.
- Identifies the target skill (`weekly-study-notes`, `financial-summary`), explicit filename references (e.g., `"file called DEMO-ledger-March"`), entity names (`"DEMO Trading"`), and reporting timeframes (`"this week"`, `"March 2026"`).
- Rejects unsupported queries safely with actionable explanations.

### 2. Skill Registry (`backend/app/orchestration/skill_registry.py`)
- Discovers and registers version-controlled skills directly from `skills/*/SKILL.md` folders.
- Parses YAML frontmatter (`name`, `description`, `triggers`, `version`).
- Dynamically loads instructions on demand, separating skill definitions from application infrastructure.

### 3. Google Drive Read-Only Connector (`backend/app/connectors/google_drive.py`)
- Interfaces with the Google Drive v3 REST API using OAuth 2.0 authorization.
- Strictly requests `https://www.googleapis.com/auth/drive.readonly` and structurally excludes write, update, delete, or permission-altering endpoints.
- Exports Google Docs to plain text and streams binary/tabular media.
- Features an offline `MockDriveClient` for offline testing and evaluation.

### 4. Document Discovery & Disambiguation (`backend/app/documents/discovery.py`)
- Ranks candidate documents according to semantic keyword matches, filename proximity, and temporal recency.
- **Disambiguation Guarantee**: When multiple candidate files are equally plausible (e.g., Draft A vs Draft B), the engine halts automatic selection and presents candidate choices to the user for explicit confirmation.

### 5. Multi-Format Document Extractor (`backend/app/documents/extractor.py`)
- Extracts readable plain text and structured tabular data from Google Docs, Markdown (`.md`), Plain Text (`.txt`), CSV (`.csv`), TSV (`.tsv`), JSON (`.json`), and PDF (`.pdf`).
- Explicitly flags when scanned PDFs require OCR instead of hallucinating content.
- Applies configurable size limits (default 50,000 characters) with truncation warnings.

### 6. Evidence Grounding & Citation Tracker (`backend/app/documents/evidence.py`)
- Attaches source document name, ID, and traceable anchors (Row #s for tabular ledgers, Line #s for narrative notes) to each factual claim.
- Ensures absence of fabricated page numbers or citations.

### 7. Deterministic Financial Calculation Engine (`backend/app/services/calculations.py`)
- Performs all financial ledger calculations exclusively using Python's exact `Decimal` arithmetic.
- Detects data anomalies: missing fields, duplicate transactions, inconsistent amounts, and unclassified categories.
- Generates transparent calculation formulas and human verification checklists.

### 8. Structural & Factual Validator (`backend/app/services/validator.py`)
- Enforces the Project 1 formatting contract for study notes (topic headings, bold key terms, and **EXACTLY THREE (3)** review questions without pre-populated answers).
- Verifies that financial summaries match deterministic Decimal totals.
- Flags unverified results as `DRAFT` pending human sign-off.
