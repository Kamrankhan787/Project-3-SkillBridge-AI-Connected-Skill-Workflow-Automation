'use client';

import React from 'react';
import { HardDrive, CheckCircle2, AlertTriangle, LogIn, LogOut } from 'lucide-react';
import { startGoogleOAuth, logoutGoogle } from '../lib/api';

export default function DriveStatusBadge({ status, onRefresh }) {
  const isLive = status?.is_authenticated && !status?.is_mock_mode;
  const isMock = status?.is_mock_mode || !status?.is_authenticated;

  const handleConnect = async () => {
    try {
      const data = await startGoogleOAuth();
      if (data?.authorization_url) {
        window.location.href = data.authorization_url;
      }
    } catch (err) {
      alert(`OAuth Error: ${err.message}`);
    }
  };

  const handleDisconnect = async () => {
    try {
      await logoutGoogle();
      if (onRefresh) onRefresh();
    } catch (err) {
      alert(`Logout Error: ${err.message}`);
    }
  };

  return (
    <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', flexWrap: 'wrap' }}>
      {isLive ? (
        <div className="badge badge-live" style={{ padding: '0.4rem 0.9rem', fontSize: '0.8rem' }}>
          <CheckCircle2 size={16} />
          <span>Live Google Drive Connected ({status.user_email || 'Authenticated'})</span>
        </div>
      ) : (
        <div className="badge badge-mock" style={{ padding: '0.4rem 0.9rem', fontSize: '0.8rem' }}>
          <AlertTriangle size={16} />
          <span>Offline Mock Drive Provider (Demo Mode)</span>
        </div>
      )}

      {isLive ? (
        <button
          onClick={handleDisconnect}
          className="btn-secondary"
          style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', padding: '0.35rem 0.75rem' }}
          title="Disconnect Google Account"
        >
          <LogOut size={14} />
          <span>Disconnect</span>
        </button>
      ) : (
        <button
          onClick={handleConnect}
          className="btn-secondary"
          style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', padding: '0.35rem 0.75rem' }}
          title="Connect Google Drive with Read-Only Scope"
        >
          <LogIn size={14} />
          <span>Connect Google Account</span>
        </button>
      )}
    </div>
  );
}
