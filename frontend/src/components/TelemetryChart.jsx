import React, { useState, useEffect } from 'react';
import { 
  LineChart, 
  Line, 
  XAxis, 
  YAxis, 
  CartesianGrid, 
  Tooltip, 
  ResponsiveContainer 
} from 'recharts';
import { telemetryApi } from '../api/robotsApi';

function TelemetryChart({ robotId }) {
  const [data, setData] = useState([]);

  useEffect(() => {
    if (!robotId) return;

    const fetchHistory = async () => {
      try {
        const history = await telemetryApi.history(robotId, 20);
        const formatted = history.map(h => ({
          time: new Date(h.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' }),
          battery: h.battery_pct,
          speed: h.speed_ms
        }));
        setData(formatted);
      } catch (err) {
        console.error('Failed to fetch telemetry history:', err);
      }
    };

    fetchHistory();
    const interval = setInterval(fetchHistory, 5000); // Polling for the chart data
    return () => clearInterval(interval);
  }, [robotId]);

  if (data.length === 0) {
    return <div className="empty-state">Loading telemetry stream...</div>;
  }

  return (
    <div style={{ width: '100%', height: '100%' }}>
      <ResponsiveContainer width="100%" height="100%">
        <LineChart data={data} margin={{ top: 5, right: 5, left: -20, bottom: 0 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
          <XAxis 
            dataKey="time" 
            hide={true}
          />
          <YAxis 
            stroke="var(--text-muted)" 
            fontSize={10} 
            domain={[0, 100]}
          />
          <Tooltip 
            contentStyle={{ 
              backgroundColor: 'var(--bg-800)', 
              borderColor: 'var(--border)',
              borderRadius: 'var(--radius-sm)',
              fontSize: '11px',
              fontFamily: 'var(--font-mono)'
            }}
          />
          <Line 
            type="monotone" 
            dataKey="battery" 
            stroke="var(--yellow)" 
            strokeWidth={2} 
            dot={false}
            isAnimationActive={false}
          />
          <Line 
            type="monotone" 
            dataKey="speed" 
            stroke="var(--accent)" 
            strokeWidth={2} 
            dot={false}
            isAnimationActive={false}
          />
        </LineChart>
      </ResponsiveContainer>
      <div className="flex justify-between mt-8 text-muted text-sm mono" style={{ fontSize: '9px', justifyContent: 'space-between' }}>
        <span className="flex items-center gap-8"><div className="ws-dot connected" style={{ width: '6px', height: '6px' }} /> BATTERY (%)</span>
        <span className="flex items-center gap-8"><div className="ws-dot connected" style={{ width: '6px', height: '6px', backgroundColor: 'var(--accent)', boxShadow: 'none' }} /> SPEED (m/s)</span>
      </div>
    </div>
  );
}

export default TelemetryChart;
