import React, { useState } from 'react';
import { 
  Square, 
  MapPin, 
  Home, 
  Zap, 
  RotateCcw, 
  Loader2 
} from 'lucide-react';
import { commandsApi } from '../api/robotsApi';

function CommandPanel({ robotId, status }) {
  const [loading, setLoading] = useState(null);

  const handleCommand = async (type, params = {}) => {
    setLoading(type);
    try {
      await commandsApi.dispatch({
        robot_id: robotId,
        command_type: type,
        params
      });
      console.info(`Dispatched ${type} to ${robotId}`);
    } catch (err) {
      console.error(`Failed to dispatch ${type}:`, err);
    } finally {
      // Simulate delay for UI feedback
      setTimeout(() => setLoading(null), 1000);
    }
  };

  const isOffline = status === 'OFFLINE';

  return (
    <div className="flex flex-col gap-12 mt-12 pt-12" style={{ borderTop: '1px solid var(--border)' }}>
      <div className="stat-label" style={{ fontSize: '10px' }}>Dispatch Control</div>
      
      <div className="command-grid">
        <button 
          className="cmd-btn danger" 
          onClick={() => handleCommand('STOP')}
          disabled={isOffline || loading === 'STOP'}
        >
          {loading === 'STOP' ? <Loader2 className="spinner" size={16} /> : <Square size={16} />}
          E-STOP
        </button>

        <button 
          className="cmd-btn" 
          onClick={() => handleCommand('MOVE', { x: Math.random() * 100, y: Math.random() * 80 })}
          disabled={isOffline || loading === 'MOVE'}
        >
          {loading === 'MOVE' ? <Loader2 className="spinner" size={16} /> : <MapPin size={16} />}
          RANDOM MOVE
        </button>

        <button 
          className="cmd-btn" 
          onClick={() => handleCommand('HOME')}
          disabled={isOffline || loading === 'HOME'}
        >
          {loading === 'HOME' ? <Loader2 className="spinner" size={16} /> : <Home size={16} />}
          GO HOME
        </button>

        <button 
          className="cmd-btn warning" 
          onClick={() => handleCommand('CHARGE')}
          disabled={isOffline || loading === 'CHARGE'}
        >
          {loading === 'CHARGE' ? <Loader2 className="spinner" size={16} /> : <Zap size={16} />}
          DOCK
        </button>
      </div>

      <button 
        className="cmd-btn w-full" 
        onClick={() => handleCommand('REBOOT')}
        disabled={loading === 'REBOOT'}
        style={{ marginTop: '4px' }}
      >
        {loading === 'REBOOT' ? <Loader2 className="spinner" size={16} /> : <RotateCcw size={16} />}
        REBOOT SYSTEM
      </button>
    </div>
  );
}

export default CommandPanel;
