"""
SkillBridge AI - API Request and Response Schemas
Defines pydantic models for API validation and serialization.
"""
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from app.documents.discovery import DocumentCandidate
from app.documents.evidence import EvidenceBundle
from app.services.validator import ValidationResult
from app.orchestration.workflow_engine import WorkflowStepLog


class WorkflowExecutionRequest(BaseModel):
    prompt: str = Field(..., description="Natural language user task or command.")
    selected_file_id: Optional[str] = Field(None, description="Optional explicit file ID chosen by user to resolve ambiguity.")


class WorkflowResponse(BaseModel):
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


class DriveStatusResponse(BaseModel):
    is_authenticated: bool
    user_email: Optional[str] = None
    user_name: Optional[str] = None
    scope: Optional[str] = None
    is_strictly_readonly: bool
    is_mock_mode: bool
    configured_in_env: bool


class SkillInfo(BaseModel):
    name: str
    description: str
    triggers: List[str]
    version: str


class HealthResponse(BaseModel):
    status: str
    app: str
    version: str
    mock_drive_available: bool
    has_google_credentials: bool
    has_openai_key: bool
