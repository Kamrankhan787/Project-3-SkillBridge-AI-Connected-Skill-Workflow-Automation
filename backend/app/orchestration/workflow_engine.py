"""
SkillBridge AI - Workflow Orchestration Engine
Executes end-to-end automated pipelines:
User Request -> Intent -> Discovery -> Extraction -> Skill Execution -> Validation -> Grounded Result
"""
import uuid
import logging
from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field

from app.orchestration.intent_router import intent_router, IntentParseResult
from app.orchestration.skill_registry import skill_registry
from app.connectors.google_drive import ReadOnlyDriveClient, MockDriveClient
from app.documents.discovery import discovery_service, DiscoveryResult, DocumentCandidate
from app.documents.extractor import extractor, ExtractedDocument
from app.documents.evidence import EvidenceBundle
from app.skills.study_notes import study_notes_skill, StudyNotesExecutionResult
from app.skills.financial_summary import financial_summary_skill, FinancialSummaryExecutionResult
from app.services.validator import ValidationResult
from app.config import settings

logger = logging.getLogger("skillbridge.orchestration.workflow_engine")


class WorkflowStepLog(BaseModel):
    step_name: str
    status: str  # "completed", "in_progress", "failed", "pending", "needs_clarification"
    detail: str


class WorkflowExecutionResponse(BaseModel):
    workflow_id: str
    user_prompt: str
    status: str  # "success", "needs_clarification", "failed"
    skill_selected: Optional[str] = None
    source_document: Optional[DocumentCandidate] = None
    candidate_documents: List[DocumentCandidate] = Field(default_factory=list)
    is_mock_drive: bool = False
    result_markdown: Optional[str] = None
    validation: Optional[ValidationResult] = None
    evidence: Optional[EvidenceBundle] = None
    warnings: List[str] = Field(default_factory=list)
    steps: List[WorkflowStepLog] = Field(default_factory=list)
    clarification_message: Optional[str] = None


class WorkflowEngine:
    """
    Coordinates end-to-end skill executions with live or mock Google Drive connectors.
    """

    def execute_workflow(
        self,
        prompt: str,
        session_data: Optional[Dict[str, Any]] = None,
        selected_file_id: Optional[str] = None
    ) -> WorkflowExecutionResponse:
        workflow_id = str(uuid.uuid4())
        steps: List[WorkflowStepLog] = []
        warnings: List[str] = []

        logger.info(f"Starting workflow {workflow_id} for prompt: '{prompt}'")

        # Step 1: Drive Client Initialization
        drive_client, is_mock = self._resolve_drive_client(session_data)
        mode_label = "MOCK / DEMO Provider (Offline)" if is_mock else "LIVE Authorized Google Drive"

        # Step 2: Intent Routing
        steps.append(WorkflowStepLog(step_name="Intent Detection", status="in_progress", detail="Analyzing user request..."))
        intent = intent_router.parse_intent(prompt)

        # If user explicitly provided a file ID in follow-up, infer skill from file if needed
        if (intent.needs_clarification or not intent.skill_name) and selected_file_id:
            try:
                meta = drive_client.get_file_metadata(selected_file_id)
                fname = meta.get("name", "").lower()
                if any(k in fname for k in ["ledger", "csv", "expense", "trading"]):
                    intent.skill_name = "financial-summary"
                    intent.needs_clarification = False
                elif any(k in fname for k in ["note", "lecture", "bio", "class", "study"]):
                    intent.skill_name = "weekly-study-notes"
                    intent.needs_clarification = False
            except Exception:
                pass

        if intent.needs_clarification or not intent.skill_name:
            steps[-1].status = "needs_clarification"
            steps[-1].detail = intent.reasoning
            return WorkflowExecutionResponse(
                workflow_id=workflow_id,
                user_prompt=prompt,
                status="needs_clarification",
                clarification_message=intent.clarification_question or "Could not determine intent.",
                steps=steps,
            )

        steps[-1].status = "completed"
        steps[-1].detail = f"Identified skill '{intent.skill_name}' (confidence: {intent.confidence})."

        # Step 3: Drive Connection Log
        steps.append(WorkflowStepLog(step_name="Drive Connection", status="completed", detail=f"Connected using {mode_label}."))

        # Step 4: Document Discovery & Disambiguation
        steps.append(WorkflowStepLog(step_name="Document Discovery", status="in_progress", detail="Searching Drive for relevant documents..."))

        if selected_file_id:
            try:
                meta = drive_client.get_file_metadata(selected_file_id)
                cand = DocumentCandidate(
                    id=meta["id"],
                    name=meta["name"],
                    mimeType=meta["mimeType"],
                    modifiedTime=meta.get("modifiedTime"),
                    size=meta.get("size"),
                    webViewLink=meta.get("webViewLink"),
                    relevance_score=1.0,
                    match_reasons=["Direct user selection from candidate list."],
                )
                discovery = DiscoveryResult(
                    selected_document=cand,
                    candidates=[cand],
                    is_ambiguous=False,
                    search_query_used=cand.name,
                    is_mock=is_mock,
                )
            except Exception as e:
                steps[-1].status = "failed"
                steps[-1].detail = f"Failed to retrieve selected file ID {selected_file_id}: {e}"
                return WorkflowExecutionResponse(
                    workflow_id=workflow_id,
                    user_prompt=prompt,
                    status="failed",
                    warnings=[f"Error finding file: {e}"],
                    steps=steps,
                )
        else:
            discovery = discovery_service.discover_document(
                drive_client=drive_client,
                search_query=intent.target_search_query,
                explicit_filename=intent.explicit_filename,
                time_period=intent.time_period,
                is_mock=is_mock,
            )

        if discovery.is_ambiguous:
            steps[-1].status = "needs_clarification"
            steps[-1].detail = f"Found {len(discovery.candidates)} ambiguous candidate files."
            return WorkflowExecutionResponse(
                workflow_id=workflow_id,
                user_prompt=prompt,
                status="needs_clarification",
                skill_selected=intent.skill_name,
                candidate_documents=discovery.candidates,
                clarification_message=discovery.clarification_message,
                is_mock_drive=is_mock,
                steps=steps,
            )

        if not discovery.selected_document:
            steps[-1].status = "failed"
            steps[-1].detail = discovery.clarification_message or "No matching documents found."
            return WorkflowExecutionResponse(
                workflow_id=workflow_id,
                user_prompt=prompt,
                status="failed",
                skill_selected=intent.skill_name,
                clarification_message=discovery.clarification_message,
                is_mock_drive=is_mock,
                steps=steps,
            )

        target_doc = discovery.selected_document
        steps[-1].status = "completed"
        steps[-1].detail = f"Selected document '{target_doc.name}' (ID: {target_doc.id})."

        # Step 5: Document Extraction
        steps.append(WorkflowStepLog(step_name="Content Extraction", status="in_progress", detail=f"Extracting content from '{target_doc.name}'..."))
        try:
            content_bytes = drive_client.download_file_bytes(target_doc.id, target_doc.mimeType)
            extracted = extractor.extract(
                content_bytes=content_bytes,
                file_id=target_doc.id,
                file_name=target_doc.name,
                mime_type=target_doc.mimeType,
            )
            warnings.extend(extracted.extraction_warnings)
            steps[-1].status = "completed"
            steps[-1].detail = f"Extracted {extracted.character_count} characters across {extracted.line_count} lines."
        except Exception as e:
            steps[-1].status = "failed"
            steps[-1].detail = f"Extraction failed: {e}"
            return WorkflowExecutionResponse(
                workflow_id=workflow_id,
                user_prompt=prompt,
                status="failed",
                skill_selected=intent.skill_name,
                source_document=target_doc,
                warnings=[str(e)],
                steps=steps,
                is_mock_drive=is_mock,
            )

        # Step 6: Skill Execution & Validation
        steps.append(WorkflowStepLog(step_name="Skill Execution", status="in_progress", detail=f"Executing skill '{intent.skill_name}'..."))

        if intent.skill_name == "weekly-study-notes":
            skill_result = study_notes_skill.execute(
                document_text=extracted.content_text,
                source_name=target_doc.name,
                source_file_id=target_doc.id,
                source_mime_type=target_doc.mimeType,
                user_intent=prompt,
            )
            result_markdown = skill_result.formatted_notes_markdown
            validation = skill_result.validation
            evidence = skill_result.evidence
            warnings.extend(skill_result.warnings)

        elif intent.skill_name == "financial-summary":
            skill_result = financial_summary_skill.execute(
                structured_rows=extracted.structured_rows,
                raw_document_text=extracted.content_text,
                source_name=target_doc.name,
                source_file_id=target_doc.id,
                entity_name=intent.entity_name or "DEMO Trading",
                reporting_period=intent.time_period or "March 2026",
            )
            result_markdown = skill_result.formatted_summary_markdown
            validation = skill_result.validation
            evidence = skill_result.evidence
            warnings.extend(skill_result.warnings)
        else:
            steps[-1].status = "failed"
            steps[-1].detail = f"Unsupported skill: {intent.skill_name}"
            return WorkflowExecutionResponse(
                workflow_id=workflow_id,
                user_prompt=prompt,
                status="failed",
                steps=steps,
                is_mock_drive=is_mock,
            )

        steps[-1].status = "completed"
        steps[-1].detail = f"Execution finished. Validation score: {validation.score if validation else 1.0}."

        return WorkflowExecutionResponse(
            workflow_id=workflow_id,
            user_prompt=prompt,
            status="success",
            skill_selected=intent.skill_name,
            source_document=target_doc,
            candidate_documents=discovery.candidates,
            is_mock_drive=is_mock,
            result_markdown=result_markdown,
            validation=validation,
            evidence=evidence,
            warnings=list(set(warnings)),
            steps=steps,
        )

    def _resolve_drive_client(self, session_data: Optional[Dict[str, Any]]):
        if session_data and session_data.get("access_token"):
            try:
                from google.oauth2.credentials import Credentials
                creds = Credentials(
                    token=session_data.get("access_token"),
                    refresh_token=session_data.get("refresh_token"),
                    token_uri="https://oauth2.googleapis.com/token",
                    client_id=settings.GOOGLE_CLIENT_ID,
                    client_secret=settings.GOOGLE_CLIENT_SECRET,
                    scopes=[settings.GOOGLE_DRIVE_SCOPE],
                )
                return ReadOnlyDriveClient(creds), False
            except Exception as e:
                logger.warning(f"Failed to initialize live Drive credentials: {e}. Falling back to mock client.")

        return MockDriveClient(), True


workflow_engine = WorkflowEngine()
