# Google Drive API & OAuth 2.0 Setup Guide

SkillBridge AI operates under strictly read-only permissions (`drive.readonly`) to ensure your Google Drive contents remain untouched and unmodified.

Follow these steps to configure live Google Drive integration.

---

## 1. Create a Google Cloud Project

1. Go to the [Google Cloud Console](https://console.cloud.google.com/).
2. Click the project dropdown in the top navigation bar and select **New Project**.
3. Name your project (e.g., `SkillBridge-AI-Workflow`) and click **Create**.

---

## 2. Enable the Google Drive API

1. In your project dashboard, navigate to **APIs & Services** &rarr; **Library**.
2. Search for **Google Drive API**.
3. Click on **Google Drive API** and select **Enable**.

---

## 3. Configure OAuth Consent Screen

1. In the left navigation, select **APIs & Services** &rarr; **OAuth consent screen**.
2. Choose **External** user type and click **Create**.
3. Fill in required App Information:
   - **App name**: `SkillBridge AI`
   - **User support email**: Your email address
   - **Developer contact information**: Your email address
4. Click **Save and Continue**.
5. In the **Scopes** step, click **Add or Remove Scopes**:
   - Filter and select: `https://www.googleapis.com/auth/drive.readonly`
   - Also ensure `openid`, `.../auth/userinfo.email`, and `.../auth/userinfo.profile` are checked.
   - Click **Update** and **Save and Continue**.
6. In the **Test users** step:
   - Click **Add Users** and add your own Google email address.
   - Click **Save and Continue**.

---

## 4. Create OAuth 2.0 Web Client Credentials

1. Navigate to **APIs & Services** &rarr; **Credentials**.
2. Click **Create Credentials** &rarr; **OAuth client ID**.
3. Set **Application type** to **Web application**.
4. Set **Name** to `SkillBridge AI Local Web Client`.
5. Under **Authorized redirect URIs**, click **Add URI** and enter:
   ```text
   http://localhost:8000/auth/google/callback
   ```
6. Click **Create**.
7. Copy your **Client ID** and **Client Secret**.

---

## 5. Configure Your Local `.env` File

Open the `.env` file in the project root (created from `.env.example`) and paste your credentials:

```bash
GOOGLE_CLIENT_ID=your_client_id_here.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=your_client_secret_here
GOOGLE_REDIRECT_URI=http://localhost:8000/auth/google/callback
GOOGLE_DRIVE_SCOPE=https://www.googleapis.com/auth/drive.readonly
```

Restart your backend server (`.\run.ps1 backend`).

---

## 6. Authorize Access in SkillBridge AI

1. Open the SkillBridge AI web interface at [http://localhost:3000](http://localhost:3000).
2. The status badge will show **Offline Mock Drive Provider (Demo Mode)** until connected.
3. Click **Connect Google Account**.
4. You will be redirected to Google's consent screen. Sign in with the test user account added in Step 3.
5. Review the permissions requested: Google will explicitly confirm that SkillBridge AI is only requesting permission to **See and download your Google Drive files**.
6. Click **Continue**.
7. Upon successful authentication, you will be redirected back to `http://localhost:3000` with the status badge displaying:
   `Live Google Drive Connected (your.email@example.com)`.

---

## 7. Security & Privacy Guarantees

- **No Write Access**: The application cannot create, delete, overwrite, or share files.
- **Tokens Kept Server-Side**: Access tokens are stored in cryptographically signed HTTP-only cookies and never sent to browser JavaScript.
- **Revocable**: You can revoke access at any time directly through [Google Account Permissions](https://myaccount.google.com/permissions) or by clicking **Disconnect** in the UI.
