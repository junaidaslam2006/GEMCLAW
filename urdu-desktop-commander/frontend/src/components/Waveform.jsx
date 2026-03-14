import React, { useEffect, useRef } from 'react';

export default function Waveform({ analyser, dataArray }) {
  const canvasRef = useRef(null);

  useEffect(() => {
    if (!analyser || !dataArray || !canvasRef.current) return;

    const canvas = canvasRef.current;
    const ctx = canvas.getContext('2d');
    let animId;

    const render = () => {
      animId = requestAnimationFrame(render);
      analyser.getByteFrequencyData(dataArray);

      const w = canvas.width;
      const h = canvas.height;
      const barW = (w / dataArray.length) * 2.5;

      ctx.clearRect(0, 0, w, h);

      let x = 0;
      for (let i = 0; i < dataArray.length; i++) {
        const barH = (dataArray[i] / 255) * h;
        ctx.fillStyle = `rgb(0, ${Math.min(255, 150 + dataArray[i])}, 255)`;
        ctx.fillRect(x, h - barH, barW, barH);
        x += barW + 1;
      }
    };

    render();
    return () => cancelAnimationFrame(animId);
  }, [analyser, dataArray]);

  return (
    <div className="waveform-bar glass">
      {analyser ? (
        <canvas ref={canvasRef} width={800} height={60} />
      ) : (
        <div className="waveform-flat" />
      )}
    </div>
  );
}
