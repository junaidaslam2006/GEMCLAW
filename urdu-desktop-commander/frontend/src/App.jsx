import React, { useEffect } from 'react';
import StatusBar from './components/StatusBar';
import ConnectButton from './components/ConnectButton';
import Waveform from './components/Waveform';
import CommandLog from './components/CommandLog';
import { useWebSocket } from './hooks/useWebSocket';

const WS_URL = 'ws://localhost:8765';

function App() {
  const {
    status,
    transcript,
    lastReply,
    history,
    connect,
    disconnect,
    toggleRecording,
    analyser,
    dataArray,
  } = useWebSocket(WS_URL);

  const stopApp = () => {
    disconnect();
  };

  return (
    <div className="app-container">
      {/* Background Glows */}
      <div className="bg-glow-1" />
      <div className="bg-glow-2" />

      {/* Top Bar */}
      <StatusBar status={status} />

      {/* Main Content */}
      <div className="center-area">
        {/* Big Connect Button */}
        <ConnectButton
          status={status}
          connect={connect}
          toggleRecording={toggleRecording}
        />

        {/* Audio Visualizer */}
        <Waveform analyser={analyser} dataArray={dataArray} />

        {/* Status Text */}
        <div className="status-text">
          {status === 'EXECUTING' && `⚡ ${lastReply || 'Executing your command...'}`}
        </div>

        {/* Bottom Panels */}
        <CommandLog transcript={transcript} history={history} />
      </div>

      {/* Footer */}
      <div className="footer">
        <button className="footer-btn btn-stop" onClick={stopApp}>
          <span style={{ fontSize: 18 }}>🛑</span> Emergency Stop
        </button>
        <button className="footer-btn btn-minimize" onClick={() => console.log('Minimize')}>
          Minimize
        </button>
      </div>

      {/* Toast */}
      {status === 'EXECUTING' && (
        <div className="toast">
          <span style={{ fontSize: 18 }}>⚡</span>
          Executing action...
        </div>
      )}
    </div>
  );
}

export default App;
