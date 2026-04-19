import React from 'react';
import { 
  AlertTriangle, 
  Info, 
  AlertOctagon, 
  CheckCircle2 
} from 'lucide-react';
import { format } from 'date-fns';

function AlertFeed({ alerts }) {
  if (alerts.length === 0) {
    return (
      <div className="empty-state">
        <CheckCircle2 size={32} strokeWidth={1} style={{ marginBottom: '12px', opacity: 0.5 }} />
        No active alerts. System healthy.
      </div>
    );
  }

  const getIcon = (severity) => {
    switch (severity) {
      case 'error': return <AlertOctagon size={16} className="text-red" />;
      case 'warning': return <AlertTriangle size={16} className="text-yellow" />;
      default: return <Info size={16} className="text-accent" />;
    }
  };

  return (
    <div className="alert-list">
      {alerts.map((alert, idx) => (
        <div key={`${alert.timestamp}-${idx}`} className={`alert-item ${alert.severity || 'info'}`}>
          <div style={{ marginTop: '2px' }}>
            {getIcon(alert.severity)}
          </div>
          <div className="alert-msg">
            <div className="flex items-center gap-8 mb-4">
              <span className="mono font-bold" style={{ fontSize: '11px', color: 'var(--accent)' }}>
                {alert.robot_id}
              </span>
            </div>
            {alert.message}
          </div>
          <div className="alert-time">
            {format(new Date(alert.timestamp), 'HH:mm:ss')}
          </div>
        </div>
      ))}
    </div>
  );
}

export default AlertFeed;
