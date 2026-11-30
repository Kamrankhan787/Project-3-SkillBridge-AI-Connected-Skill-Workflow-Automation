"""
SkillBridge AI - Application Configuration
Configures environment variables, Google OAuth parameters, LLM settings,
security tokens, and operational modes.
"""
from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    APP_NAME: str = "SkillBridge AI"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: str = Field(default="development")
    DEBUG: bool = True

    # Server configuration
    HOST: str = "127.0.0.1"
    PORT: int = 8099
    FRONTEND_URL: str = "http://localhost:3000"

    # Google OAuth 2.0 Settings (Strictly Read-Only Drive)
    GOOGLE_CLIENT_ID: Optional[str] = Field(default=None)
    GOOGLE_CLIENT_SECRET: Optional[str] = Field(default=None)
    GOOGLE_REDIRECT_URI: str = "http://localhost:8099/auth/google/callback"
    GOOGLE_DRIVE_SCOPE: str = "https://www.googleapis.com/auth/drive.readonly"

    # Session & CSRF Security
    SESSION_SECRET_KEY: str = Field(
        default="skillbridge-secret-key-change-in-production-min-32-chars-long"
    )
    SESSION_COOKIE_NAME: str = "skillbridge_session"
    SESSION_COOKIE_MAX_AGE_SECONDS: int = 86400  # 24 hours

    # LLM Settings
    OPENAI_API_KEY: Optional[str] = Field(default=None)
    OPENAI_MODEL: str = "gpt-4o-mini"
    OPENAI_TIMEOUT_SECONDS: float = 30.0

    # Processing Safety & Extraction Limits
    MAX_DOCUMENT_CHARACTERS: int = 50_000
    MAX_DISCOVERY_CANDIDATES: int = 10
    MOCK_DRIVE_FALLBACK_ALLOWED: bool = True

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Ensure application branding cannot be overridden by unrelated environment variables
        self.APP_NAME = "SkillBridge AI"

    @property
    def has_google_credentials(self) -> bool:
        return bool(
            self.GOOGLE_CLIENT_ID
            and self.GOOGLE_CLIENT_SECRET
            and not self.GOOGLE_CLIENT_ID.startswith("your_")
        )

    @property
    def has_openai_key(self) -> bool:
        return bool(self.OPENAI_API_KEY and not self.OPENAI_API_KEY.startswith("your_"))


settings = Settings()
