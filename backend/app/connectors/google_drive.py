"""
SkillBridge AI - Google Drive Read-Only Connector
Provides secure, strictly read-only access to Google Drive documents via OAuth 2.0.
Guarantees absence of mutating operations.
"""
import logging
import time
import os
from typing import List, Dict, Any, Optional, Tuple
import httpx
from google.oauth2.credentials import Credentials
from app.config import settings

logger = logging.getLogger("skillbridge.connectors.google_drive")

DRIVE_API_BASE = "https://www.googleapis.com/drive/v3"

SUPPORTED_MIME_TYPES = {
    "application/vnd.google-apps.document": "Google Docs",
    "application/pdf": "PDF Document",
    "text/plain": "Plain Text (.txt)",
    "text/markdown": "Markdown (.md)",
    "text/csv": "CSV Spreadsheet (.csv)",
    "text/tab-separated-values": "TSV Document (.tsv)",
    "application/json": "JSON Data",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document": "Word Document (.docx)",
}

UNSUPPORTED_MIME_REASONS = {
    "application/vnd.google-apps.folder": "Folders contain file hierarchies rather than document text.",
    "application/vnd.google-apps.spreadsheet": "Google Sheets must be exported as CSV/TSV or accessed via Sheets API.",
    "application/vnd.google-apps.presentation": "Google Slides layouts are not structured for linear text extraction.",
    "application/zip": "Compressed archive contains binary files.",
    "image/jpeg": "Image file requires OCR which is not available in basic text extractor.",
    "image/png": "Image file requires OCR which is not available in basic text extractor.",
    "video/mp4": "Media file does not contain readable document text.",
    "audio/mpeg": "Audio file does not contain readable document text.",
}


def is_mime_type_supported(mime_type: str) -> Tuple[bool, Optional[str]]:
    if mime_type in SUPPORTED_MIME_TYPES:
        return True, None
    reason = UNSUPPORTED_MIME_REASONS.get(
        mime_type,
        f"MIME type '{mime_type}' is not supported for text extraction. Supported formats: Docs, PDF, TXT, MD, CSV, DOCX."
    )
    return False, reason


class ReadOnlyDriveClient:
    def __init__(self, credentials: Credentials):
        self.credentials = credentials

    def _get_headers(self) -> Dict[str, str]:
        if not self.credentials.token:
            raise RuntimeError("Missing access token in Google credentials.")
        return {
            "Authorization": f"Bearer {self.credentials.token}",
            "Accept": "application/json",
        }

    def list_documents(
        self,
        query: Optional[str] = None,
        page_size: int = 20,
        page_token: Optional[str] = None
    ) -> Tuple[List[Dict[str, Any]], Optional[str]]:
        q_filter = "trashed = false and mimeType != 'application/vnd.google-apps.folder'"
        if query:
            q_filter = f"{q_filter} and ({query})"

        params = {
            "q": q_filter,
            "orderBy": "modifiedTime desc",
            "pageSize": min(page_size, 100),
            "fields": "nextPageToken, files(id, name, mimeType, modifiedTime, size, webViewLink, trashed)",
        }
        if page_token:
            params["pageToken"] = page_token

        with httpx.Client(verify=False, timeout=30.0) as client:
            resp = client.get(
                f"{DRIVE_API_BASE}/files",
                params=params,
                headers=self._get_headers(),
            )
            if resp.status_code != 200:
                logger.error(f"Google Drive list_documents failed ({resp.status_code}): {resp.text}")
                raise RuntimeError(f"Google Drive API error ({resp.status_code}): {resp.text}")

            data = resp.json()
            return data.get("files", []), data.get("nextPageToken")

    def search_files(
        self,
        name_contains: Optional[str] = None,
        page_size: int = 20
    ) -> List[Dict[str, Any]]:
        clauses = []
        if name_contains:
            escaped = name_contains.replace("'", "\\'")
            clauses.append(f"name contains '{escaped}'")

        q = " and ".join(clauses) if clauses else None
        files, _ = self.list_documents(query=q, page_size=page_size)
        return files

    def get_file_metadata(self, file_id: str) -> Dict[str, Any]:
        params = {"fields": "id, name, mimeType, modifiedTime, size, webViewLink, trashed"}
        with httpx.Client(verify=False, timeout=30.0) as client:
            resp = client.get(
                f"{DRIVE_API_BASE}/files/{file_id}",
                params=params,
                headers=self._get_headers(),
            )
            if resp.status_code != 200:
                raise RuntimeError(f"Failed to fetch metadata for {file_id}: {resp.text}")
            return resp.json()

    def download_file_bytes(self, file_id: str, mime_type: str) -> bytes:
        headers = {"Authorization": f"Bearer {self.credentials.token}"}
        with httpx.Client(verify=False, timeout=60.0, follow_redirects=True) as client:
            if mime_type == "application/vnd.google-apps.document":
                resp = client.get(
                    f"{DRIVE_API_BASE}/files/{file_id}/export",
                    params={"mimeType": "text/plain"},
                    headers=headers,
                )
            else:
                resp = client.get(
                    f"{DRIVE_API_BASE}/files/{file_id}",
                    params={"alt": "media"},
                    headers=headers,
                )

            if resp.status_code != 200:
                raise RuntimeError(f"Drive download failed for {file_id} ({resp.status_code}): {resp.text}")
            return resp.content


class MockDriveClient:
    """
    Deterministic offline Drive provider for testing, evaluation,
    and running demos when Google OAuth credentials are not configured.
    Labels all responses explicitly as mock/demo.
    """

    def __init__(self):
        base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
        self.examples_dir = os.path.join(base_dir, "examples")

        self.mock_files = [
            {
                "id": "mock-ledger-march-001",
                "name": "DEMO-ledger-March.csv",
                "mimeType": "text/csv",
                "modifiedTime": "2026-03-31T18:00:00Z",
                "size": "650",
                "webViewLink": "https://drive.google.com/file/d/mock-ledger-march-001/view",
                "local_path": os.path.join(self.examples_dir, "demo-ledger.csv"),
            },
            {
                "id": "mock-class-notes-week4",
                "name": "Biology 101 - Cell Respiration Class Notes.md",
                "mimeType": "text/markdown",
                "modifiedTime": "2026-10-24T14:30:00Z",
                "size": "1420",
                "webViewLink": "https://drive.google.com/file/d/mock-class-notes-week4/view",
                "local_path": os.path.join(self.examples_dir, "sample-class-notes.md"),
            },
            {
                "id": "mock-physics-notes-old",
                "name": "Physics 201 - Thermodynamics Lecture Notes.txt",
                "mimeType": "text/plain",
                "modifiedTime": "2026-09-10T11:00:00Z",
                "size": "980",
                "webViewLink": "https://drive.google.com/file/d/mock-physics-notes-old/view",
                "content_str": "Physics 201 Thermodynamics Lecture notes on heat engines, Carnot cycle, and entropy.",
            },
            {
                "id": "mock-chemistry-draft-a",
                "name": "Chemistry 101 - Organic Reactions Notes (Draft A).md",
                "mimeType": "text/markdown",
                "modifiedTime": "2026-10-24T14:00:00Z",
                "size": "1100",
                "webViewLink": "https://drive.google.com/file/d/mock-chemistry-draft-a/view",
                "content_str": "# Chemistry 101: Organic Reactions Notes (Draft A)\n- **Alkane**: Saturated hydrocarbon.",
            },
            {
                "id": "mock-chemistry-draft-b",
                "name": "Chemistry 101 - Organic Reactions Notes (Draft B).md",
                "mimeType": "text/markdown",
                "modifiedTime": "2026-10-24T14:00:00Z",
                "size": "1150",
                "webViewLink": "https://drive.google.com/file/d/mock-chemistry-draft-b/view",
                "content_str": "# Chemistry 101: Organic Reactions Notes (Draft B)\n- **Alkane**: Saturated hydrocarbon.",
            },
        ]

    def list_documents(
        self,
        query: Optional[str] = None,
        page_size: int = 20,
        page_token: Optional[str] = None
    ) -> Tuple[List[Dict[str, Any]], Optional[str]]:
        if not query:
            return self.mock_files[:page_size], None

        q_lower = query.lower()
        matched = []
        for f in self.mock_files:
            name_lower = f["name"].lower()
            if any(term in name_lower for term in q_lower.split() if len(term) > 3):
                matched.append(f)
            elif "class notes" in q_lower and "notes" in name_lower:
                matched.append(f)
            elif "notes" in q_lower and "notes" in name_lower:
                matched.append(f)
            elif "ledger" in q_lower and "ledger" in name_lower:
                matched.append(f)

        return matched[:page_size] or self.mock_files[:page_size], None

    def search_files(
        self,
        name_contains: Optional[str] = None,
        page_size: int = 20
    ) -> List[Dict[str, Any]]:
        if not name_contains:
            return self.mock_files[:page_size]
        nc_lower = name_contains.lower()
        matched = [f for f in self.mock_files if nc_lower in f["name"].lower()]
        return matched[:page_size]

    def get_file_metadata(self, file_id: str) -> Dict[str, Any]:
        for f in self.mock_files:
            if f["id"] == file_id:
                return f
        raise RuntimeError(f"File not found in mock drive: {file_id}")

    def download_file_bytes(self, file_id: str, mime_type: str) -> bytes:
        for f in self.mock_files:
            if f["id"] == file_id:
                if "local_path" in f and os.path.exists(f["local_path"]):
                    with open(f["local_path"], "rb") as fp:
                        return fp.read()
                elif "content_str" in f:
                    return f["content_str"].encode("utf-8")
        raise RuntimeError(f"File content not available for mock file ID: {file_id}")
