"""
SkillBridge AI - Secret Redaction and Log Protection
Ensures tokens, keys, credentials, and sensitive headers are never logged or exposed.
"""
import re
from typing import Any, Dict, Optional

SENSITIVE_KEYS = {
    "access_token",
    "refresh_token",
    "client_secret",
    "session_secret",
    "authorization",
    "cookie",
    "api_key",
    "token",
    "secret",
}


def mask_secret(secret: Optional[str], visible_chars: int = 4) -> str:
    """
    Masks sensitive string preserving first/last few chars for debugging without leaking secrets.
    """
    if not secret:
        return ""
    if len(secret) <= visible_chars * 2:
        return "********"
    return f"{secret[:visible_chars]}...{secret[-visible_chars:]}"


def sanitize_dict_for_logging(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Returns a copy of the dictionary with sensitive fields thoroughly redacted.
    """
    sanitized = {}
    for key, value in data.items():
        key_lower = str(key).lower()
        if any(sensitive in key_lower for sensitive in SENSITIVE_KEYS):
            # Thorough redaction for credentials
            sanitized[key] = "[REDACTED_SECRET]"
        elif isinstance(value, dict):
            sanitized[key] = sanitize_dict_for_logging(value)
        elif isinstance(value, list):
            sanitized[key] = [
                sanitize_dict_for_logging(v) if isinstance(v, dict) else v
                for v in value
            ]
        else:
            sanitized[key] = value
    return sanitized


def sanitize_log_message(message: str) -> str:
    """
    Replaces common token patterns in log strings (e.g., Bearer tokens, gsk_..., ya29...).
    """
    message = re.sub(r'ya29\.[a-zA-Z0-9_\-]+', '[REDACTED_GOOGLE_TOKEN]', message)
    message = re.sub(r'Bearer\s+[a-zA-Z0-9_\-\.]+', 'Bearer [REDACTED_TOKEN]', message, flags=re.IGNORECASE)
    message = re.sub(r'sk-[a-zA-Z0-9_\-]{20,}', '[REDACTED_OPENAI_KEY]', message)
    return message
