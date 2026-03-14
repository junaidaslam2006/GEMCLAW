import React from 'react';

export default function StatusBar({ status }) {
  const orbClass = {
    'IDLE': 'orb-idle',
    'CONNECTED': 'orb-connected',
    'LISTENING': 'orb-listening',
    'THINKING': 'orb-thinking',
    'EXECUTING': 'orb-executing',
  }[status] || 'orb-idle';

  const statusLabel = {
    'IDLE': 'Disconnected',
    'CONNECTED': 'Ready',
    'LISTENING': 'Listening...',
    'THINKING': 'Thinking...',
    'EXECUTING': 'Executing...',
  }[status] || status;

  return (
    <div className="topbar">
      <div className="topbar-logo">
        <div className="logo-box">UDC</div>
        <div className="topbar-title">Urdu Desktop Commander</div>
      </div>
      <div className="topbar-status glass">
        <div className="status-label">
          <div className="status-eng">{status}</div>
          <div className="status-urdu">{statusLabel}</div>
        </div>
        <div className={`status-orb ${orbClass}`} />
      </div>
    </div>
  );
}
