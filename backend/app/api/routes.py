"""
SkillBridge AI - API Routes
Endpoints for health, OAuth flow, Drive status, skill discovery, and workflow execution.
"""
import urllib.parse
import logging
from typing import Dict, Any, Optional, List
import httpx
from fastapi import APIRouter, Request, Response, HTTPException, status
from fastapi.responses import RedirectResponse

from app.config import settings
from app.api.schemas import (
    WorkflowExecutionRequest,
    WorkflowResponse,
    DriveStatusResponse,
    SkillInfo,
    HealthResponse,
)
from app.orchestration.workflow_engine import workflow_engine
from app.orchestration.skill_registry import skill_registry
from app.security.oauth import (
    generate_oauth_state,
    verify_oauth_state,
    serialize_session,
    deserialize_session,
    verify_strictly_readonly_scope,
)

logger = logging.getLogger("skillbridge.api.routes")

router = APIRouter()

GOOGLE_AUTH_ENDPOINT = "https://accounts.google.com/o/oauth2/v2/auth"
GOOGLE_TOKEN_ENDPOINT = "https://oauth2.googleapis.com/token"
GOOGLE_USERINFO_ENDPOINT = "https://www.googleapis.com/oauth2/v3/userinfo"


def _get_session_data(request: Request) -> Optional[Dict[str, Any]]:
    cookie_val = request.cookies.get(settings.SESSION_COOKIE_NAME)
    return deserialize_session(cookie_val)


@router.get("/")
def root():
    """Root endpoint providing API overview and available routes."""
    return {
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "ok",
        "docs_url": "/docs",
        "endpoints": {
            "health": "GET /health",
            "skills": "GET /skills",
            "drive_status": "GET /drive/status",
            "google_oauth_start": "GET /auth/google/start",
            "execute_workflow": "POST /workflows/execute",
        },
    }


@router.get("/health", response_model=HealthResponse)
def get_health():
    """Health check endpoint indicating configuration status."""
    return HealthResponse(
        status="ok",
        app=settings.APP_NAME,
        version=settings.APP_VERSION,
        mock_drive_available=True,
        has_google_credentials=settings.has_google_credentials,
        has_openai_key=settings.has_openai_key,
    )


@router.get("/skills", response_model=List[SkillInfo])
def list_registered_skills():
    """Returns list of currently registered version-controlled skills."""
    skills = skill_registry.list_skills()
    return [
        SkillInfo(
            name=s.name,
            description=s.description,
            triggers=s.triggers,
            version=s.version,
        )
        for s in skills
    ]


@router.get("/auth/google/start")
def start_google_oauth():
    """
    Constructs Google OAuth 2.0 authorization URL with strictly read-only scope
    and CSRF-protected signed state token.
    """
    if not settings.has_google_credentials:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                "Google OAuth credentials (GOOGLE_CLIENT_ID / GOOGLE_CLIENT_SECRET) are not configured. "
                "You can test workflows using the offline Mock Drive provider or configure your credentials in .env."
            ),
        )

    state = generate_oauth_state()
    params = {
        "client_id": settings.GOOGLE_CLIENT_ID,
        "redirect_uri": settings.GOOGLE_REDIRECT_URI,
        "response_type": "code",
        "scope": f"{settings.GOOGLE_DRIVE_SCOPE} openid email profile",
        "access_type": "offline",
        "prompt": "consent",
        "state": state,
        "include_granted_scopes": "true",
    }
    url = f"{GOOGLE_AUTH_ENDPOINT}?{urllib.parse.urlencode(params)}"
    return {"authorization_url": url, "state": state}


@router.get("/auth/google/callback")
async def google_oauth_callback(code: str, state: str, response: Response):
    """
    Validates CSRF state, exchanges authorization code for tokens, enforces read-only scope,
    and sets tamper-proof HTTP-only cookie.
    """
    if not verify_oauth_state(state):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired OAuth state token. Request rejected for CSRF protection.",
        )

    payload = {
        "code": code,
        "client_id": settings.GOOGLE_CLIENT_ID,
        "client_secret": settings.GOOGLE_CLIENT_SECRET,
        "redirect_uri": settings.GOOGLE_REDIRECT_URI,
        "grant_type": "authorization_code",
    }

    async with httpx.AsyncClient(verify=False, timeout=15.0) as client:
        resp = await client.post(GOOGLE_TOKEN_ENDPOINT, data=payload)
        if resp.status_code != 200:
            logger.error(f"Google token exchange failed: {resp.text}")
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=f"Google token exchange failed ({resp.status_code}): {resp.text}",
            )
        token_data = resp.json()

    # Enforce strictly read-only permission scope
    granted_scope = token_data.get("scope", "")
    if not verify_strictly_readonly_scope(granted_scope):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Security violation: Granted scope contains write privileges. Refusing credentials.",
        )

    user_email = None
    user_name = None
    access_token = token_data.get("access_token")

    if access_token:
        try:
            async with httpx.AsyncClient(verify=False, timeout=10.0) as client:
                info_resp = await client.get(
                    GOOGLE_USERINFO_ENDPOINT,
                    headers={"Authorization": f"Bearer {access_token}"},
                )
                if info_resp.status_code == 200:
                    info_data = info_resp.json()
                    user_email = info_data.get("email")
                    user_name = info_data.get("name")
        except Exception as e:
            logger.warning(f"Could not fetch user profile: {e}")

    session_data = {
        "access_token": access_token,
        "refresh_token": token_data.get("refresh_token"),
        "user_email": user_email,
        "user_name": user_name,
        "scope": granted_scope,
    }

    cookie_val = serialize_session(session_data)
    redirect_target = f"{settings.FRONTEND_URL}?oauth_success=true"

    is_prod = settings.ENVIRONMENT.lower() == "production"
    redirect_resp = RedirectResponse(url=redirect_target, status_code=status.HTTP_302_FOUND)
    redirect_resp.set_cookie(
        key=settings.SESSION_COOKIE_NAME,
        value=cookie_val,
        httponly=True,
        secure=is_prod,
        samesite="none" if is_prod else "lax",
        max_age=settings.SESSION_COOKIE_MAX_AGE_SECONDS,
    )
    return redirect_resp


@router.post("/auth/logout")
def logout(response: Response):
    """Clears session cookie and disconnects Google account."""
    response.delete_cookie(settings.SESSION_COOKIE_NAME)
    return {"message": "Logged out successfully."}


@router.get("/drive/status", response_model=DriveStatusResponse)
def get_drive_status(request: Request):
    """
    Returns current Google Drive connectivity status and whether mock or live mode is active.
    """
    session = _get_session_data(request)
    if session and session.get("access_token"):
        return DriveStatusResponse(
            is_authenticated=True,
            user_email=session.get("user_email"),
            user_name=session.get("user_name"),
            scope=session.get("scope"),
            is_strictly_readonly=True,
            is_mock_mode=False,
            configured_in_env=settings.has_google_credentials,
        )

    # Offline / Mock provider mode
    return DriveStatusResponse(
        is_authenticated=False,
        user_email=None,
        user_name=None,
        scope="offline.demo.provider",
        is_strictly_readonly=True,
        is_mock_mode=True,
        configured_in_env=settings.has_google_credentials,
    )


@router.post("/workflows/execute", response_model=WorkflowResponse)
def execute_workflow_route(payload: WorkflowExecutionRequest, request: Request):
    """
    Main orchestration endpoint:
    Natural-language request -> Intent detection -> Skill selection -> Read-only connector ->
    Document extraction -> Skill execution -> Validation -> Final grounded result.
    """
    session = _get_session_data(request)
    result = workflow_engine.execute_workflow(
        prompt=payload.prompt,
        session_data=session,
        selected_file_id=payload.selected_file_id,
    )
    return result
