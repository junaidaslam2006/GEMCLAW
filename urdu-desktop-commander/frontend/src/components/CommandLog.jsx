import React from 'react';

export default function CommandLog({ transcript, history }) {
  return (
    <div className="panels">
      {/* Last Command */}
      <div className="panel glass" style={{ textAlign: 'center' }}>
        <h3 className="panel-title">Last Command</h3>
        <div className="last-cmd-text">
          {transcript || 'No command yet...'}
        </div>
      </div>

      {/* History Log */}
      <div className="panel glass">
        <h3 className="panel-title">Command History</h3>
        <div className="log-list">
          {history.length === 0 ? (
            <div className="log-empty">No commands recorded</div>
          ) : (
            history.map((item, idx) => (
              <div key={idx} className="log-item">
                <span className="log-check">✅</span>
                <div style={{ flex: 1 }}>
                  <div className="log-text">{item.text}</div>
                  <div className="log-reply">{item.reply}</div>
                </div>
                <span className="log-time">{item.time}</span>
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  );
}
