"""
SkillBridge AI - Document Discovery & Disambiguation
Discovers candidate files in Google Drive, ranks them according to query intent and temporal criteria,
and detects ambiguous matches that require human clarification.
"""
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime, timezone
from pydantic import BaseModel, Field

logger = logging.getLogger("skillbridge.documents.discovery")


class DocumentCandidate(BaseModel):
    id: str
    name: str
    mimeType: str
    modifiedTime: Optional[str] = None
    size: Optional[str] = None
    webViewLink: Optional[str] = None
    relevance_score: float = 0.0
    match_reasons: List[str] = Field(default_factory=list)


class DiscoveryResult(BaseModel):
    selected_document: Optional[DocumentCandidate] = None
    candidates: List[DocumentCandidate] = Field(default_factory=list)
    is_ambiguous: bool = False
    clarification_message: Optional[str] = None
    search_query_used: str = ""
    is_mock: bool = False


class DocumentDiscoveryService:
    """
    Ranks files based on filename relevance, time horizons, and intent criteria.
    Guarantees that ambiguous matches trigger human-in-the-loop clarification.
    """

    def discover_document(
        self,
        drive_client: Any,
        search_query: str,
        explicit_filename: Optional[str] = None,
        time_period: Optional[str] = None,
        is_mock: bool = False
    ) -> DiscoveryResult:
        logger.info(f"Discovering document with query='{search_query}', explicit='{explicit_filename}', period='{time_period}'")

        # 1. If explicit filename provided, search specifically for that file name
        if explicit_filename:
            files = drive_client.search_files(name_contains=explicit_filename, page_size=10)
            if not files:
                # Try without extension or with base name
                base_name = explicit_filename.split(".")[0]
                files = drive_client.search_files(name_contains=base_name, page_size=10)

            if not files:
                return DiscoveryResult(
                    selected_document=None,
                    candidates=[],
                    is_ambiguous=False,
                    clarification_message=f"No files matching '{explicit_filename}' were found in the connected Google Drive.",
                    search_query_used=explicit_filename,
                    is_mock=is_mock,
                )

            # Score candidates against explicit name
            scored_candidates = []
            for f in files:
                score = 1.0 if explicit_filename.lower() in f["name"].lower() else 0.8
                cand = DocumentCandidate(
                    id=f["id"],
                    name=f["name"],
                    mimeType=f["mimeType"],
                    modifiedTime=f.get("modifiedTime"),
                    size=f.get("size"),
                    webViewLink=f.get("webViewLink"),
                    relevance_score=score,
                    match_reasons=[f"Matches explicit filename reference '{explicit_filename}'"],
                )
                scored_candidates.append(cand)

            if len(scored_candidates) == 1:
                return DiscoveryResult(
                    selected_document=scored_candidates[0],
                    candidates=scored_candidates,
                    is_ambiguous=False,
                    search_query_used=explicit_filename,
                    is_mock=is_mock,
                )
            else:
                # Check if one is an exact match
                exact = [c for c in scored_candidates if c.name.lower() == explicit_filename.lower() or c.name.lower().startswith(explicit_filename.lower())]
                if len(exact) == 1:
                    return DiscoveryResult(
                        selected_document=exact[0],
                        candidates=scored_candidates,
                        is_ambiguous=False,
                        search_query_used=explicit_filename,
                        is_mock=is_mock,
                    )
                else:
                    return DiscoveryResult(
                        selected_document=None,
                        candidates=scored_candidates,
                        is_ambiguous=True,
                        clarification_message=(
                            f"Multiple files match '{explicit_filename}'. Please specify which file you would like to analyze."
                        ),
                        search_query_used=explicit_filename,
                        is_mock=is_mock,
                    )

        # 2. General Query Search (e.g., 'class notes', 'this week's notes')
        keywords = [k for k in search_query.lower().split() if len(k) > 2]
        files, _ = drive_client.list_documents(page_size=25)

        scored_candidates: List[DocumentCandidate] = []
        for f in files:
            name_lower = f["name"].lower()
            reasons = []
            score = 0.0

            # Match keyword tokens
            matches = [k for k in keywords if k in name_lower]
            if matches:
                score += len(matches) * 0.3
                reasons.append(f"Name contains {', '.join(matches)}")

            # Temporal / Recency bonus
            mod_time = f.get("modifiedTime")
            if mod_time:
                try:
                    # Parse ISO 8601
                    mod_dt = datetime.fromisoformat(mod_time.replace("Z", "+00:00"))
                    now = datetime.now(timezone.utc)
                    age_days = (now - mod_dt).days
                    if age_days <= 7:
                        score += 0.3
                        reasons.append(f"Modified recently ({age_days} days ago)")
                    elif age_days <= 30:
                        score += 0.1
                except Exception:
                    pass

            if score > 0.2:
                scored_candidates.append(
                    DocumentCandidate(
                        id=f["id"],
                        name=f["name"],
                        mimeType=f["mimeType"],
                        modifiedTime=f.get("modifiedTime"),
                        size=f.get("size"),
                        webViewLink=f.get("webViewLink"),
                        relevance_score=round(score, 2),
                        match_reasons=reasons,
                    )
                )

        # Sort candidates descending by score
        scored_candidates.sort(key=lambda c: c.relevance_score, reverse=True)

        if not scored_candidates:
            # Fall back to first supported recent file if available
            return DiscoveryResult(
                selected_document=None,
                candidates=[],
                is_ambiguous=False,
                clarification_message=f"No relevant documents found matching '{search_query}'.",
                search_query_used=search_query,
                is_mock=is_mock,
            )

        # Ambiguity check: if top 2 candidates have equal or near-equal scores
        # Threshold is 0.2+ so that even keyword-only matches trigger disambiguation
        if len(scored_candidates) >= 2:
            top = scored_candidates[0]
            second = scored_candidates[1]
            if abs(top.relevance_score - second.relevance_score) < 0.1 and top.relevance_score >= 0.2:
                # Ambiguous! Never silently pick
                return DiscoveryResult(
                    selected_document=None,
                    candidates=scored_candidates[:4],
                    is_ambiguous=True,
                    clarification_message=(
                        f"Found multiple candidate documents matching '{search_query}'. "
                        "Please select the specific document you want to process."
                    ),
                    search_query_used=search_query,
                    is_mock=is_mock,
                )

        # Clear winner
        return DiscoveryResult(
            selected_document=scored_candidates[0],
            candidates=scored_candidates[:5],
            is_ambiguous=False,
            search_query_used=search_query,
            is_mock=is_mock,
        )


discovery_service = DocumentDiscoveryService()
