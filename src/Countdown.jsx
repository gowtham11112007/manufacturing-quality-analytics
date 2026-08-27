import { useState, useEffect } from 'react';

export default function Countdown({ initialSeconds = 59 }) {
  const [seconds, setSeconds] = useState(initialSeconds);

  useEffect(() => {
    // Stop the timer at 0
    if (seconds <= 0) return;
    
    // Decrease the seconds every 1000ms (1 second)
    const timer = setInterval(() => {
      setSeconds(prev => prev - 1);
    }, 1000);
    
    // Cleanup the interval on unmount
    return () => clearInterval(timer);
  }, [seconds]);

  return (
    <div className="flex flex-col items-center justify-center p-8 bg-slate-900 rounded-2xl text-white shadow-xl shadow-blue-900/20">
      <h3 className="text-sm font-bold text-slate-400 uppercase tracking-widest mb-4">Time Remaining</h3>
      
      {/* DaisyUI Countdown Flow translated to React */}
      <span className="countdown font-mono text-6xl">
        <span 
          style={{ 
            "--value": seconds,
            "--digits": 2 
          }} 
          aria-live="polite" 
          aria-label={String(seconds)}
        >
          {seconds}
        </span>
      </span>
      
    </div>
  );
}
