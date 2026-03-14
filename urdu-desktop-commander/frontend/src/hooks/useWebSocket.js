import { useState, useRef, useCallback } from 'react';

export function useWebSocket(url) {
  const [status, setStatus] = useState('IDLE');
  const [transcript, setTranscript] = useState('');
  const [lastReply, setLastReply] = useState('');
  const [history, setHistory] = useState([]);

  const wsRef = useRef(null);
  const mediaRecorderRef = useRef(null);
  const audioContextRef = useRef(null);
  const analyserRef = useRef(null);
  const dataArrayRef = useRef(null);
  const streamRef = useRef(null);
  const currentTranscriptRef = useRef('');

  const connect = useCallback(() => {
    if (wsRef.current?.readyState === WebSocket.OPEN) return;

    setStatus('THINKING');

    try {
      const ws = new WebSocket(url);

      ws.onopen = () => {
        console.log('Connected to Python Bridge');
        setStatus('CONNECTED');
      };

      ws.onmessage = (event) => {
        const data = JSON.parse(event.data);

        switch (data.type) {
          case 'status':
            setStatus(data.status);
            break;
          case 'transcript':
            setTranscript(data.text);
            currentTranscriptRef.current = data.text;
            break;
          case 'completed':
            setLastReply(data.reply);
            setHistory((prev) =>
              [
                {
                  text: currentTranscriptRef.current || '...',
                  time: new Date().toLocaleTimeString(),
                  reply: data.reply,
                },
                ...prev,
              ].slice(0, 20)
            );
            setStatus('CONNECTED');
            break;
          case 'error':
            console.error('Backend Error:', data.message);
            setTranscript('Error: ' + data.message);
            setStatus('CONNECTED');
            break;
        }
      };

      ws.onclose = () => {
        console.log('WebSocket disconnected');
        setStatus('IDLE');
        stopRecording();
      };

      ws.onerror = (err) => {
        console.error('WebSocket error:', err);
        setStatus('IDLE');
      };

      wsRef.current = ws;
    } catch (err) {
      console.error(err);
      setStatus('IDLE');
    }
  }, [url]);

  const disconnect = useCallback(() => {
    stopRecording();
    if (wsRef.current) {
      wsRef.current.close();
    }
    setStatus('IDLE');
  }, []);

  const startRecording = async () => {
    if (status !== 'CONNECTED') return;

    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      streamRef.current = stream;

      // Web Audio API for visualization
      const audioCtx = new (window.AudioContext || window.webkitAudioContext)();
      const analyser = audioCtx.createAnalyser();
      analyser.fftSize = 256;
      const source = audioCtx.createMediaStreamSource(stream);
      source.connect(analyser);

      audioContextRef.current = audioCtx;
      analyserRef.current = analyser;
      dataArrayRef.current = new Uint8Array(analyser.frequencyBinCount);

      // MediaRecorder to send audio chunks
      const mimeType = MediaRecorder.isTypeSupported('audio/webm;codecs=opus')
        ? 'audio/webm;codecs=opus'
        : 'audio/webm';
      const recorder = new MediaRecorder(stream, { mimeType });

      recorder.ondataavailable = (e) => {
        if (e.data.size > 0 && wsRef.current?.readyState === WebSocket.OPEN) {
          wsRef.current.send(e.data);
        }
      };

      recorder.onstart = () => {
        setStatus('LISTENING');
        setTranscript('Listening...');
      };

      recorder.onstop = () => {
        if (wsRef.current?.readyState === WebSocket.OPEN) {
          wsRef.current.send(
            JSON.stringify({ type: 'stop_recording', mimeType })
          );
        }
        setStatus('THINKING');
        stream.getTracks().forEach((t) => t.stop());
      };

      recorder.start(500);
      mediaRecorderRef.current = recorder;
    } catch (err) {
      console.error('Mic access denied:', err);
      setTranscript('Error: Microphone access denied');
    }
  };

  const stopRecording = () => {
    if (
      mediaRecorderRef.current &&
      mediaRecorderRef.current.state === 'recording'
    ) {
      mediaRecorderRef.current.stop();
    }
    if (audioContextRef.current) {
      audioContextRef.current.close().catch(() => {});
      audioContextRef.current = null;
    }
  };

  const toggleRecording = () => {
    if (status === 'LISTENING') stopRecording();
    else if (status === 'CONNECTED') startRecording();
  };

  return {
    status,
    transcript,
    lastReply,
    history,
    connect,
    disconnect,
    toggleRecording,
    analyser: analyserRef.current,
    dataArray: dataArrayRef.current,
  };
}
