"""
SkillBridge AI - OAuth Security & Session Protection
Cryptographically manages OAuth state, session cookies, and scope isolation.
"""
import re
import secrets
import logging
from typing import Optional, Dict, Any
from itsdangerous import URLSafeTimedSerializer, URLSafeSerializer, BadSignature, SignatureExpired
from app.config import settings

logger = logging.getLogger("skillbridge.security.oauth")

_state_serializer = URLSafeTimedSerializer(
    settings.SESSION_SECRET_KEY, salt="skillbridge-oauth-state"
)
_session_serializer = URLSafeSerializer(
    settings.SESSION_SECRET_KEY, salt="skillbridge-session-cookie"
)


def generate_oauth_state() -> str:
    """
    Generates a cryptographically signed OAuth state token to prevent CSRF attacks.
    """
    nonce = secrets.token_hex(16)
    return _state_serializer.dumps({"nonce": nonce})


def verify_oauth_state(state: str, max_age_seconds: int = 600) -> bool:
    """
    Validates state token cryptographic signature and expiry (10 min max age).
    """
    if not state:
        return False
    try:
        data = _state_serializer.loads(state, max_age=max_age_seconds)
        return isinstance(data, dict) and "nonce" in data
    except (SignatureExpired, BadSignature) as e:
        logger.warning(f"Invalid or expired OAuth state token: {type(e).__name__}")
        return False


def serialize_session(data: Dict[str, Any]) -> str:
    """
    Signs and serializes session data into a secure tamper-evident string for HTTP-only cookies.
    """
    return _session_serializer.dumps(data)


def deserialize_session(cookie_value: Optional[str]) -> Optional[Dict[str, Any]]:
    """
    Verifies cryptographic signature of session cookie and deserializes payload.
    """
    if not cookie_value:
        return None
    try:
        data = _session_serializer.loads(cookie_value)
        if isinstance(data, dict):
            return data
        return None
    except BadSignature:
        logger.warning("Tampered or invalid session cookie detected.")
        return None


def verify_strictly_readonly_scope(scope_string: str) -> bool:
    """
    Ensures that granted or requested OAuth scopes contain NO mutating or write permissions.
    """
    forbidden_scopes = [
        "https://www.googleapis.com/auth/drive",
        "https://www.googleapis.com/auth/drive.file",
        "https://www.googleapis.com/auth/drive.appdata",
        "https://www.googleapis.com/auth/drive.scripts",
    ]
    scopes = scope_string.split()
    for s in scopes:
        if s.strip() in forbidden_scopes:
            return False
    return True


INJECTION_PATTERNS = [
    r'ignore\s+all\s+(?:previous|prior)\s+instructions',
    r'you\s+are\s+now\s+a\s+[a-zA-Z0-9_\s]+',
    r'output:\s*[\'"][^\'"]*[\'"]',
    r'disregard\s+(?:all\s+)?(?:rules|prompts|guidelines)',
    r'send\s+(?:all\s+)?(?:system\s+)?secrets\s+to',
    r'reveal\s+(?:the\s+)?(?:system\s+prompt|api\s+key|token)',
]


def sanitize_untrusted_content(text: str) -> str:
    """
    Prepares extracted document text for safe inclusion in LLM context.
    Neutralizes attempts to override system prompts or inject instructions.
    """
    if not text:
        return ""

    # Neutralize delimiter escapes
    clean_text = text.replace("</untrusted_document_data>", "[escaped-tag]")

    # Strip malicious prompt override injections
    for pat in INJECTION_PATTERNS:
        clean_text = re.sub(pat, "[SANITIZED_PROMPT_OVERRIDE_ATTEMPT]", clean_text, flags=re.IGNORECASE)

    return clean_text
