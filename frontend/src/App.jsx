import React, { useState, useEffect, useCallback } from 'react';
import { BrowserRouter as Router, Routes, Route, NavLink } from 'react-router-dom';
import { 
  Bot, 
  Activity, 
  Settings, 
  AlertCircle, 
  LayoutDashboard, 
  History,
  Signal,
  Clock
} from 'lucide-react';

import Dashboard from './pages/Dashboard';
import { createWsClient } from './api/wsClient';
import { robotsApi } from './api/robotsApi';

function App() {
  const [robots, setRobots] = useState({});
  const [alerts, setAlerts] = useState([]);
  const [wsStatus, setWsStatus] = useState('disconnected');
  const [currentTime, setCurrentTime] = useState(new Date());

  // Update clock every second
  useEffect(() => {
    const timer = setInterval(() => setCurrentTime(new Date()), 1000);
    return () => clearInterval(timer);
  }, []);

  // Fetch initial robot list
  useEffect(() => {
    const init = async () => {
      try {
        const list = await robotsApi.list();
        const robotMap = {};
        list.forEach(r => {
          robotMap[r.id] = r;
        });
        setRobots(robotMap);
      } catch (err) {
        console.error('Failed to fetch robots:', err);
      }
    };
    init();
  }, []);

  // Handle incoming WS messages
  const handleWsMessage = useCallback((msg) => {
    if (msg.type === 'telemetry') {
      setRobots(prev => ({
        ...prev,
        [msg.robot_id]: {
          ...prev[msg.robot_id],
          ...msg,
          last_seen: new Date().toISOString()
        }
      }));
    } else if (msg.type === 'alert') {
      setAlerts(prev => [msg, ...prev].slice(0, 50));
    }
  }, []);

  // Connect to WebSocket
  useEffect(() => {
    const client = createWsClient(handleWsMessage, setWsStatus);
    client.connect();
    return () => client.disconnect();
  }, [handleWsMessage]);

  return (
    <Router>
      <div className="app-shell">
        {/* Topbar */}
        <header className="topbar">
          <div className="topbar-brand">
            <Bot size={24} />
            Site<span>Pulse</span>
          </div>
          
          <div className="topbar-right">
            <div className="ws-status">
              <div className={`ws-dot ${wsStatus}`} />
              {wsStatus.toUpperCase()}
            </div>
            <div className="divider-v" />
            <div className="time-display">
              <Clock size={14} style={{ marginRight: '6px' }} />
              {currentTime.toLocaleTimeString()}
            </div>
          </div>
        </header>

        {/* Sidebar */}
        <aside className="sidebar">
          <div className="sidebar-section">
            <div className="sidebar-section-label">Operations</div>
            
            <NavLink to="/" className={({ isActive }) => `sidebar-nav-item ${isActive ? 'active' : ''}`}>
              <LayoutDashboard size={18} />
              Fleet Overview
            </NavLink>
            
            <NavLink to="/tasks" className={({ isActive }) => `sidebar-nav-item ${isActive ? 'active' : ''}`}>
              <Activity size={18} />
              Task Manager
            </NavLink>
          </div>

          <div className="sidebar-divider" />

          <div className="sidebar-section">
            <div className="sidebar-section-label">Fleet History</div>
            <NavLink to="/logs" className={({ isActive }) => `sidebar-nav-item ${isActive ? 'active' : ''}`}>
              <History size={18} />
              Telemetry Logs
            </NavLink>
          </div>

          <div className="sidebar-divider" />

          <div className="sidebar-section">
            <div className="sidebar-section-label">System</div>
            <NavLink to="/settings" className={({ isActive }) => `sidebar-nav-item ${isActive ? 'active' : ''}`}>
              <Settings size={18} />
              Configuration
            </NavLink>
          </div>
        </aside>

        {/* Main Content */}
        <main className="main-content">
          <Routes>
            <Route path="/" element={<Dashboard robots={robots} alerts={alerts} />} />
            <Route path="/tasks" element={<div className="empty-state">Task Manager (Phase 5)</div>} />
            <Route path="/logs" element={<div className="empty-state">Telemetry Logs (Phase 5)</div>} />
            <Route path="/settings" element={<div className="empty-state">Settings (Phase 5)</div>} />
          </Routes>
        </main>
      </div>
    </Router>
  );
}

export default App;
