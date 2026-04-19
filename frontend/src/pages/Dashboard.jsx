import React, { useState } from 'react';
import { 
  Activity, 
  Map as MapIcon, 
  ShieldAlert, 
  Cpu, 
  Power, 
  Wifi 
} from 'lucide-react';

import SiteMap from '../components/SiteMap';
import RobotCard from '../components/RobotCard';
import TelemetryChart from '../components/TelemetryChart';
import CommandPanel from '../components/CommandPanel';
import AlertFeed from '../components/AlertFeed';

function Dashboard({ robots, alerts }) {
  const [selectedRobotId, setSelectedRobotId] = useState(null);
  const robotList = Object.values(robots);
  const selectedRobot = robots[selectedRobotId];

  // Derived stats
  const activeRobots = robotList.filter(r => r.status && r.status !== 'OFFLINE').length;
  const chargingRobots = robotList.filter(r => r.status === 'CHARGING').length;
  const faultRobots = robotList.filter(r => r.status === 'FAULT').length;

  return (
    <div className="flex flex-col gap-24">
      {/* Top Stats */}
      <div className="stat-grid">
        <div className="stat-card">
          <div className="stat-label">Fleet Status</div>
          <div className="stat-value accent">{activeRobots}/{robotList.length}</div>
          <div className="stat-sub">Active Units Online</div>
        </div>
        <div className="stat-card">
          <div className="stat-label">Working</div>
          <div className="stat-value green">
            {robotList.filter(r => r.status === 'WORKING').length}
          </div>
          <div className="stat-sub">Units Executing Tasks</div>
        </div>
        <div className="stat-card">
          <div className="stat-label">Errors</div>
          <div className="stat-value red">{faultRobots}</div>
          <div className="stat-sub">System Faults Detected</div>
        </div>
        <div className="stat-card">
          <div className="stat-label">Avg. Battery</div>
          <div className="stat-value yellow">
            {robotList.length > 0 
              ? Math.round(robotList.reduce((acc, r) => acc + (r.battery_pct || 0), 0) / robotList.length)
              : 0}%
          </div>
          <div className="stat-sub">Across All Deployed Units</div>
        </div>
      </div>

      <div className="dashboard-grid">
        {/* Left Column: Map & Robot List */}
        <div className="dashboard-left">
          {/* Site Map */}
          <div className="card">
            <div className="card-header">
              <div className="card-title flex items-center gap-8">
                <MapIcon size={16} /> Live Site Intelligence
              </div>
              <div className="text-muted text-sm mono">ZONE A - CONSTRUCTION SITE</div>
            </div>
            <div className="site-map-wrap">
              <SiteMap 
                robots={robotList} 
                selectedId={selectedRobotId} 
                onSelect={setSelectedRobotId} 
              />
            </div>
          </div>

          {/* Robot Selector Grid */}
          <div className="card">
            <div className="card-header">
              <div className="card-title flex items-center gap-8">
                <ShieldAlert size={16} /> Fleet Units
              </div>
            </div>
            <div className="robot-grid">
              {robotList.length === 0 ? (
                <div className="empty-state">No robots detected in fleet.</div>
              ) : (
                robotList.map(robot => (
                  <RobotCard 
                    key={robot.id} 
                    robot={robot} 
                    isSelected={selectedRobotId === robot.id}
                    onSelect={() => setSelectedRobotId(robot.id)}
                  />
                ))
              )}
            </div>
          </div>
        </div>

        {/* Right Column: Detailed Control & Alerts */}
        <div className="dashboard-right">
          {/* Detailed Control Panel */}
          <div className="card">
            <div className="card-header">
              <div className="card-title">Operator Control</div>
              {selectedRobot && (
                <div className="status-badge IDLE">{selectedRobot.id}</div>
              )}
            </div>
            {selectedRobot ? (
              <div className="flex flex-col gap-12">
                <div className="robot-metrics" style={{ gridTemplateColumns: 'repeat(2, 1fr)' }}>
                  <div className="robot-metric">
                    <div className="robot-metric-label">Mode</div>
                    <div className="status-badge" style={{ marginTop: '4px' }}>
                      {selectedRobot.status}
                    </div>
                  </div>
                  <div className="robot-metric">
                    <div className="robot-metric-label">Signal</div>
                    <div className="robot-metric-value flex items-center gap-8">
                      <Wifi size={14} className="text-accent" /> Excellent
                    </div>
                  </div>
                </div>
                
                <div className="chart-wrap">
                  <TelemetryChart robotId={selectedRobotId} />
                </div>

                <CommandPanel robotId={selectedRobotId} status={selectedRobot.status} />
              </div>
            ) : (
              <div className="empty-state">
                Select a robot from the map or list to interact.
              </div>
            )}
          </div>

          {/* Alert Feed */}
          <div className="card">
            <div className="card-header">
              <div className="card-title">Event Signal Feed</div>
            </div>
            <AlertFeed alerts={alerts} />
          </div>
        </div>
      </div>
    </div>
  );
}

export default Dashboard;
