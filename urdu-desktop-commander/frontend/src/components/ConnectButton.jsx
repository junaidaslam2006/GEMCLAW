import React from 'react';

export default function ConnectButton({ status, connect, toggleRecording }) {
  const getConfig = () => {
    switch (status) {
      case 'IDLE':
        return {
          text: 'Connect',
          sub: 'Click to connect to the bridge',
          btnClass: 'btn-idle',
          icon: '⏻',
          iconClass: '',
          action: connect,
          showRipple: false,
        };
      case 'CONNECTED':
        return {
          text: 'Speak',
          sub: 'Click to give a voice command',
          btnClass: 'btn-connected',
          icon: '🎙️',
          iconClass: '',
          action: toggleRecording,
          showRipple: false,
        };
      case 'LISTENING':
        return {
          text: 'Listening...',
          sub: 'Click to stop recording',
          btnClass: 'btn-listening',
          icon: '🎙️',
          iconClass: '',
          action: toggleRecording,
          showRipple: true,
        };
      case 'THINKING':
        return {
          text: 'Thinking...',
          sub: 'Analyzing your screen & command',
          btnClass: 'btn-thinking',
          icon: '⟳',
          iconClass: 'spin',
          action: () => {},
          showRipple: false,
        };
      case 'EXECUTING':
        return {
          text: 'Executing',
          sub: 'Controlling your PC now...',
          btnClass: 'btn-executing',
          icon: '⚡',
          iconClass: 'bounce',
          action: () => {},
          showRipple: false,
        };
      default:
        return { text: 'Error', sub: '', btnClass: '', icon: '?', iconClass: '', action: () => {}, showRipple: false };
    }
  };

  const cfg = getConfig();

  return (
    <div className="btn-wrapper">
      {cfg.showRipple && (
        <>
          <div className="ripple-ring" />
          <div className="ripple-ring" />
          <div className="ripple-ring" />
        </>
      )}
      <button className={`connect-btn ${cfg.btnClass}`} onClick={cfg.action}>
        <span className={`icon ${cfg.iconClass}`}>{cfg.icon}</span>
        <span className="label">{cfg.text}</span>
      </button>
      <div className="btn-sub">{cfg.sub}</div>
    </div>
  );
}
