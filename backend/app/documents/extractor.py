"""
SkillBridge AI - Document Content Extraction
Extracts plain text and structured tabular rows from Google Drive file formats safely.
"""
import io
import csv
import json
import logging
from typing import Optional, Dict, Any, List, Tuple
from pydantic import BaseModel, Field
from app.connectors.google_drive import is_mime_type_supported
from app.config import settings

logger = logging.getLogger("skillbridge.documents.extractor")


class ExtractedDocument(BaseModel):
    file_id: str
    file_name: str
    mime_type: str
    content_text: str
    character_count: int
    line_count: int
    is_truncated: bool = False
    structured_rows: Optional[List[Dict[str, Any]]] = None
    extraction_warnings: List[str] = Field(default_factory=list)


class ExtractionError(Exception):
    """Raised when text cannot be extracted from a document."""
    pass


class DocumentExtractor:
    """
    Extracts text and tabular structures from raw file bytes.
    Protects against malformed, scanned, or oversized documents.
    """

    def extract(
        self,
        content_bytes: bytes,
        file_id: str,
        file_name: str,
        mime_type: str,
        max_chars: int = settings.MAX_DOCUMENT_CHARACTERS
    ) -> ExtractedDocument:
        if not content_bytes:
            raise ExtractionError(f"Document '{file_name}' is empty (0 bytes).")

        is_supported, unsupported_reason = is_mime_type_supported(mime_type)
        if not is_supported:
            raise ExtractionError(unsupported_reason or f"Unsupported MIME type: {mime_type}")

        extracted_text = ""
        structured_rows: Optional[List[Dict[str, Any]]] = None
        warnings: List[str] = []

        try:
            # 1. Google Docs exported text / Plain text / Markdown
            if mime_type in (
                "application/vnd.google-apps.document",
                "text/plain",
                "text/markdown",
            ):
                try:
                    extracted_text = content_bytes.decode("utf-8")
                except UnicodeDecodeError:
                    extracted_text = content_bytes.decode("latin-1", errors="replace")
                    warnings.append("Decoded using Latin-1 fallback encoding.")

            # 2. CSV / TSV tabular files
            elif mime_type in ("text/csv", "text/tab-separated-values") or file_name.lower().endswith(".csv"):
                try:
                    raw_str = content_bytes.decode("utf-8")
                except UnicodeDecodeError:
                    raw_str = content_bytes.decode("latin-1", errors="replace")
                    warnings.append("Decoded CSV using Latin-1 fallback encoding.")

                delimiter = "\t" if mime_type == "text/tab-separated-values" else ","
                # Filter out initial comment lines (like # DEMO-ledger...)
                clean_lines = [line for line in raw_str.splitlines() if not line.strip().startswith("#")]
                clean_csv = "\n".join(clean_lines)

                reader = csv.DictReader(io.StringIO(clean_csv), delimiter=delimiter)
                structured_rows = []
                for row in reader:
                    # Clean keys and values
                    cleaned_row = {
                        k.strip(): v.strip() for k, v in row.items() if k is not None and v is not None
                    }
                    if cleaned_row:
                        structured_rows.append(cleaned_row)

                extracted_text = raw_str

            # 3. JSON files
            elif mime_type == "application/json" or file_name.lower().endswith(".json"):
                raw_str = content_bytes.decode("utf-8", errors="replace")
                try:
                    data = json.loads(raw_str)
                    extracted_text = json.dumps(data, indent=2)
                    if isinstance(data, list) and all(isinstance(item, dict) for item in data):
                        structured_rows = data
                except Exception as e:
                    warnings.append(f"JSON parsing error: {e}")
                    extracted_text = raw_str

            # 4. PDF extraction
            elif mime_type == "application/pdf" or file_name.lower().endswith(".pdf"):
                try:
                    import pypdf
                    reader = pypdf.PdfReader(io.BytesIO(content_bytes))
                    pages_text = []
                    for idx, page in enumerate(reader.pages):
                        page_text = page.extract_text() or ""
                        if page_text.strip():
                            pages_text.append(f"--- Page {idx + 1} ---\n{page_text.strip()}")

                    if not pages_text:
                        raise ExtractionError(
                            f"PDF '{file_name}' contains no readable text stream. "
                            "This document appears to be scanned or image-based, which requires OCR (Optical Character Recognition). "
                            "SkillBridge AI does not fabricate text from unextractable scanned PDFs."
                        )
                    extracted_text = "\n\n".join(pages_text)
                except ExtractionError:
                    raise
                except Exception as e:
                    raise ExtractionError(f"Failed to extract PDF content: {e}")

            # 5. Word DOCX
            elif mime_type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document" or file_name.lower().endswith(".docx"):
                try:
                    import docx
                    doc = docx.Document(io.BytesIO(content_bytes))
                    paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
                    extracted_text = "\n\n".join(paragraphs)
                except ImportError:
                    warnings.append("python-docx is not available; attempted raw text parse.")
                    extracted_text = content_bytes.decode("latin-1", errors="ignore")
                except Exception as e:
                    raise ExtractionError(f"DOCX extraction error: {e}")

            else:
                raise ExtractionError(f"Handler missing for supported MIME type '{mime_type}'.")

        except ExtractionError:
            raise
        except Exception as e:
            logger.error(f"Unexpected error extracting text for {file_name} ({mime_type}): {e}")
            raise ExtractionError(f"Could not extract readable text from '{file_name}': {e}")

        extracted_text = extracted_text.strip()
        if not extracted_text:
            raise ExtractionError(f"Document '{file_name}' yielded no extractable text.")

        is_truncated = False
        if len(extracted_text) > max_chars:
            extracted_text = (
                extracted_text[:max_chars]
                + f"\n\n[SkillBridge AI Notice: Document content truncated to first {max_chars} characters for safe analysis.]"
            )
            is_truncated = True
            warnings.append(f"Document text exceeded safety limit and was truncated to {max_chars} characters.")

        line_count = len(extracted_text.splitlines())

        return ExtractedDocument(
            file_id=file_id,
            file_name=file_name,
            mime_type=mime_type,
            content_text=extracted_text,
            character_count=len(extracted_text),
            line_count=line_count,
            is_truncated=is_truncated,
            structured_rows=structured_rows,
            extraction_warnings=warnings,
        )


extractor = DocumentExtractor()
