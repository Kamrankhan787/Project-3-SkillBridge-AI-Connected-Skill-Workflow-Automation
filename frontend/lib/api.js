// API Client for SkillBridge AI Backend

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8099";

export async function fetchHealth() {
  const res = await fetch(`${API_BASE}/health`);
  if (!res.ok) throw new Error("Failed to connect to SkillBridge AI backend.");
  return res.json();
}

export async function fetchDriveStatus() {
  const res = await fetch(`${API_BASE}/drive/status`, {
    credentials: "include",
  });
  if (!res.ok) throw new Error("Failed to query Google Drive status.");
  return res.json();
}

export async function startGoogleOAuth() {
  const res = await fetch(`${API_BASE}/auth/google/start`);
  if (!res.ok) {
    const err = await res.json();
    throw new Error(err.detail || "Failed to start Google OAuth flow.");
  }
  return res.json();
}

export async function logoutGoogle() {
  const res = await fetch(`${API_BASE}/auth/logout`, {
    method: "POST",
    credentials: "include",
  });
  return res.json();
}

export async function executeWorkflow(prompt, selectedFileId = null) {
  const res = await fetch(`${API_BASE}/workflows/execute`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    credentials: "include",
    body: JSON.stringify({
      prompt: prompt,
      selected_file_id: selectedFileId,
    }),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || `Server error (${res.status})`);
  }
  return res.json();
}
