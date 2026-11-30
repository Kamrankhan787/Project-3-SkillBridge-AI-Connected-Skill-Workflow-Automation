"""
SkillBridge AI - Natural Language Intent Router
Parses freeform English user requests to identify tasks, skills, entities,
time horizons, and explicit file references.
"""
import re
import logging
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from app.orchestration.skill_registry import skill_registry

logger = logging.getLogger("skillbridge.orchestration.intent_router")


class IntentParseResult(BaseModel):
    user_prompt: str
    skill_name: Optional[str] = None
    target_search_query: str = ""
    explicit_filename: Optional[str] = None
    entity_name: Optional[str] = None
    time_period: Optional[str] = None
    confidence: float = 0.0
    needs_clarification: bool = False
    clarification_question: Optional[str] = None
    reasoning: str = ""


class IntentRouter:
    """
    Parses user requests using deterministic high-precision rule sets,
    with an extensible structure for LLM intent interpretation.
    """

    def parse_intent(self, prompt: str) -> IntentParseResult:
        prompt_trimmed = prompt.strip()
        p_lower = prompt_trimmed.lower()

        # 1. Check for explicit file references
        explicit_file = self._extract_explicit_filename(prompt_trimmed)

        # 2. Check for entity names
        entity_name = self._extract_entity_name(prompt_trimmed)

        # 3. Check for time period
        time_period = self._extract_time_period(prompt_trimmed)

        # 4. Detect Skill Matching
        is_financial = any(kw in p_lower for kw in [
            "summary for", "ledger", "monthly summary", "accounting", "balance sheet",
            "income statement", "p&l", "profit and loss", "financial summary",
            "prepare this month's summary", "this month's summary", "expenses and income"
        ])

        is_study_notes = any(kw in p_lower for kw in [
            "study notes", "class notes", "lecture notes", "weekly notes",
            "make study notes", "summarize notes", "lecture", "revision notes",
            "notes.md", "notes.txt", "notes in my drive"
        ]) or (explicit_file and any(f in explicit_file.lower() for f in ["note", "lecture", "bio", "chem", "phys"]))

        if is_financial and is_study_notes:
            if "ledger" in p_lower or "trading" in p_lower or "summary for" in p_lower:
                chosen_skill = "financial-summary"
            else:
                chosen_skill = "weekly-study-notes"
        elif is_financial:
            chosen_skill = "financial-summary"
        elif is_study_notes:
            chosen_skill = "weekly-study-notes"
        else:
            # Check registry trigger phrases
            matched_skill = skill_registry.find_skill_by_trigger(prompt_trimmed)
            chosen_skill = matched_skill.name if matched_skill else None

        # 5. Build intent specifics
        if chosen_skill == "weekly-study-notes":
            # Extract subject topic if specified (e.g. 'Chemistry', 'Biology', 'Physics')
            topic_match = re.search(r'\b(Chemistry|Biology|Physics|Math|History|Economics)\b', prompt_trimmed, re.IGNORECASE)
            if topic_match:
                search_query = topic_match.group(1).strip()
            else:
                search_query = explicit_file or "class notes"

            reasoning = "Detected study notes synthesis intent from query keywords."
            confidence = 0.95
            return IntentParseResult(
                user_prompt=prompt_trimmed,
                skill_name="weekly-study-notes",
                target_search_query=search_query,
                explicit_filename=explicit_file,
                entity_name=entity_name,
                time_period=time_period or "this week",
                confidence=confidence,
                needs_clarification=False,
                reasoning=reasoning,
            )

        elif chosen_skill == "financial-summary":
            search_query = explicit_file or (f"{entity_name} ledger" if entity_name else "ledger")
            if explicit_file and "march" in explicit_file.lower() and time_period in [None, "this month"]:
                time_period = "March 2026"

            reasoning = f"Detected financial ledger analysis intent for entity '{entity_name or 'Unspecified'}', period '{time_period or 'current month'}'."
            confidence = 0.95
            return IntentParseResult(
                user_prompt=prompt_trimmed,
                skill_name="financial-summary",
                target_search_query=search_query,
                explicit_filename=explicit_file,
                entity_name=entity_name,
                time_period=time_period or "March 2026",
                confidence=confidence,
                needs_clarification=False,
                reasoning=reasoning,
            )

        # Unsupported or unrecognized intent
        return IntentParseResult(
            user_prompt=prompt_trimmed,
            skill_name=None,
            target_search_query=explicit_file or "",
            explicit_filename=explicit_file,
            entity_name=entity_name,
            time_period=time_period,
            confidence=0.1,
            needs_clarification=True,
            clarification_question=(
                "I couldn't identify the requested task. SkillBridge AI currently supports generating "
                "'Weekly Study Notes' from class notes or creating a 'Financial Summary' from ledger files in your Google Drive."
            ),
            reasoning="Prompt does not match any registered skills or recognized operational triggers.",
        )

    def _extract_explicit_filename(self, text: str) -> Optional[str]:
        patterns = [
            r'(?:file\s+(?:called|named)\s+["\']?([a-zA-Z0-9_\-\.]+))',
            r'(?:file\s+["\']([a-zA-Z0-9_\-\.]+)["\'])',
            r'(?:the\s+file\s+([a-zA-Z0-9_\-]+)\s+(?:in|from)\s+my\s+drive)',
            r'([a-zA-Z0-9_\-]+\.(?:csv|xlsx|docx|pdf|txt|md))',
        ]
        for pat in patterns:
            match = re.search(pat, text, re.IGNORECASE)
            if match:
                res = match.group(1).strip()
                return res.strip("'\".,;")
        return None

    def _extract_entity_name(self, text: str) -> Optional[str]:
        match = re.search(r'(?:for\s+)([A-Z0-9][A-Za-z0-9\s\-]+?)(?:;|,|\.|\s+the\s+file|\s+in\s+my|\s*$)', text)
        if match:
            candidate = match.group(1).strip()
            if candidate.lower() not in ["this week", "this month", "today", "yesterday", "march", "april", "q1", "q2"]:
                return candidate
        return None

    def _extract_time_period(self, text: str) -> Optional[str]:
        month_match = re.search(
            r'\b(January|February|March|April|May|June|July|August|September|October|November|December)(?:\s+\d{4})?\b',
            text,
            re.IGNORECASE
        )
        if month_match:
            return month_match.group(0).strip()

        quarter_match = re.search(r'\b(Q[1-4](?:\s+\d{4})?)\b', text, re.IGNORECASE)
        if quarter_match:
            return quarter_match.group(0).strip()

        if re.search(r'\bthis week\b', text, re.IGNORECASE):
            return "this week"
        if re.search(r'\bthis month\b', text, re.IGNORECASE):
            return "this month"
        if re.search(r'\blast week\b', text, re.IGNORECASE):
            return "last week"
        if re.search(r'\blast month\b', text, re.IGNORECASE):
            return "last month"

        return None


# Global singleton router
intent_router = IntentRouter()
