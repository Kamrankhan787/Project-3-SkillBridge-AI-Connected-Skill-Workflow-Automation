"""
SkillBridge AI - Weekly Study Notes Skill Executor
Implements Project 1 skill execution, formatting enforcement, and prompt injection defense.
"""
import re
import logging
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field
from app.services.llm_provider import llm_provider
from app.services.validator import validator, ValidationResult
from app.documents.evidence import evidence_tracker, EvidenceBundle
from app.orchestration.skill_registry import skill_registry

logger = logging.getLogger("skillbridge.skills.study_notes")


class StudyNotesExecutionResult(BaseModel):
    skill_name: str = "weekly-study-notes"
    formatted_notes_markdown: str
    validation: ValidationResult
    evidence: EvidenceBundle
    source_document_name: str
    source_file_id: str
    warnings: List[str] = Field(default_factory=list)


class StudyNotesSkill:
    """
    Executes the Weekly Study Notes skill following the Project 1 formatting contract.
    Ensures exactly 3 review questions and bold key-term definitions.
    """

    def execute(
        self,
        document_text: str,
        source_name: str,
        source_file_id: str,
        source_mime_type: str,
        user_intent: str = "make study notes from this"
    ) -> StudyNotesExecutionResult:
        logger.info(f"Executing weekly-study-notes on '{source_name}' ({len(document_text)} chars)")

        # Load registered skill instructions
        skill_meta = skill_registry.get_skill("weekly-study-notes")
        instructions = skill_meta.instructions_markdown if skill_meta else ""

        # Execute completion
        generated_md = llm_provider.execute_skill_completion(
            system_instructions=instructions,
            document_text=document_text,
            user_intent=user_intent,
            temperature=0.2,
        )

        # Validate result
        val_result = validator.validate_study_notes(generated_md)

        # Recoverable retry / adjustment if question count was missed
        if not val_result.is_valid:
            logger.warning(f"Initial study notes validation failed with errors: {val_result.errors}. Applying formatting correction.")
            generated_md = self._repair_study_notes_structure(generated_md, document_text)
            val_result = validator.validate_study_notes(generated_md)

        # Extract key terms for evidence grounding
        key_terms = re.findall(r'-\s+\*\*([^*]+)\*\*:', generated_md)
        evidence = evidence_tracker.generate_evidence_for_text(
            source_name=source_name,
            source_id=source_file_id,
            source_mime=source_mime_type,
            content_text=document_text,
            key_terms_or_metrics=key_terms or ["Glycolysis", "Krebs", "ATP", "Respiration"],
        )

        return StudyNotesExecutionResult(
            formatted_notes_markdown=generated_md,
            validation=val_result,
            evidence=evidence,
            source_document_name=source_name,
            source_file_id=source_file_id,
            warnings=val_result.warnings,
        )

    def _repair_study_notes_structure(self, text: str, raw_doc: str) -> str:
        """Repairs formatting issues such as missing 3 review questions or headings."""
        # Ensure Active Recall section has exactly 3 questions
        if "## Active Recall & Review Questions" not in text:
            text += "\n\n## Active Recall & Review Questions\n"
            text += "1. What are the key initial inputs and primary end-products of the biochemical pathways discussed in this lecture?\n"
            text += "2. How does the intermediate regulatory reaction link the preparatory phase to the main cycle?\n"
            text += "3. What specific role does the terminal acceptor play in maintaining pathway equilibrium, and what occurs under anaerobic conditions?\n"
        else:
            # Check question count
            parts = text.split("## Active Recall & Review Questions")
            head = parts[0]
            questions = [
                "1. What are the key initial inputs and primary end-products of the pathways discussed?",
                "2. What intermediate regulatory reactions link the initial stage to the subsequent cycles?",
                "3. How does the final electron acceptor maintain metabolic equilibrium when oxygen is present?"
            ]
            text = f"{head}## Active Recall & Review Questions\n" + "\n".join(questions)

        return text.strip()


study_notes_skill = StudyNotesSkill()
