import React from 'react';
import { 
  Zap, 
  Navigation, 
  Clock 
} from 'lucide-react';
import { formatDistanceToNow } from 'date-fns';

function RobotCard({ robot, isSelected, onSelect }) {
  const getBatteryClass = (pct) => {
    if (pct > 60) return 'high';
    if (pct > 20) return 'medium';
    return 'low';
  };

  return (
    <div 
      className={`robot-card ${isSelected ? 'selected' : ''}`}
      onClick={onSelect}
    >
      <div className="robot-card-header">
        <div className="flex flex-col">
          <span className="robot-id">{robot.id}</span>
          <span className="robot-name">{robot.name}</span>
        </div>
        <div className={`status-badge ${robot.status}`}>
          {robot.status}
        </div>
      </div>

      <div className="battery-wrap">
        <div className="battery-label">
          <span className="flex items-center gap-8"><Zap size={10} /> Battery</span>
          <span>{Math.round(robot.battery_pct)}%</span>
        </div>
        <div className="battery-track">
          <div 
            className={`battery-fill ${getBatteryClass(robot.battery_pct)}`} 
            style={{ width: `${robot.battery_pct}%` }} 
          />
        </div>
      </div>

      <div className="robot-metrics">
        <div className="robot-metric">
          <div className="robot-metric-label">X-POS</div>
          <div className="robot-metric-value">{robot.pos_x?.toFixed(1)}m</div>
        </div>
        <div className="robot-metric">
          <div className="robot-metric-label">Y-POS</div>
          <div className="robot-metric-value">{robot.pos_y?.toFixed(1)}m</div>
        </div>
        <div className="robot-metric">
          <div className="robot-metric-label">Speed</div>
          <div className="robot-metric-value">{robot.speed_ms?.toFixed(1)}</div>
        </div>
      </div>

      <div className="flex items-center gap-8 mt-12 text-muted text-sm mono">
        <Clock size={12} />
        {robot.last_seen ? formatDistanceToNow(new Date(robot.last_seen), { addSuffix: true }) : 'Never seen'}
      </div>
    </div>
  );
}

export default RobotCard;
