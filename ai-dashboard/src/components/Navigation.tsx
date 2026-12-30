import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import './Navigation.css';

interface Agent {
  id: string;
  name: string;
  status: 'active' | 'idle' | 'error';
}

interface SystemMetrics {
  totalTasks?: number;
  avgResponseTime?: number;
  overallSuccessRate?: number;
}

interface NavigationProps {
  agents: Agent[];
  metrics: SystemMetrics | null;
}

export const Navigation: React.FC<NavigationProps> = ({ agents, metrics }) => {
  const location = useLocation();

  const isActive = (path: string) => location.pathname === path;

  return (
    <nav className="navigation">
      <div className="nav-header">
        <h1>🤖 AI Production Dashboard</h1>
        <p>Real-time AI Agent Management</p>
      </div>

      <div className="nav-links">
        <Link to="/" className={`nav-link ${isActive('/') ? 'active' : ''}`}>
          🏠 Dashboard
        </Link>
        <Link to="/orchestrator" className={`nav-link ${isActive('/orchestrator') ? 'active' : ''}`}>
          🎭 Orchestrator
        </Link>
        <Link to="/agents" className={`nav-link ${isActive('/agents') ? 'active' : ''}`}>
          🏛️ Agents
        </Link>
        <Link to="/analytics" className={`nav-link ${isActive('/analytics') ? 'active' : ''}`}>
          📊 Analytics
        </Link>
      </div>

      <div className="nav-metrics">
        <h3>System Status</h3>
        <div className="metric">
          <span className="metric-label">Active Agents:</span>
          <span className="metric-value">
            {agents.filter(a => a.status === 'active').length}/{agents.length}
          </span>
        </div>
        {metrics && (
          <>
            <div className="metric">
              <span className="metric-label">Total Tasks:</span>
              <span className="metric-value">{metrics.totalTasks}</span>
            </div>
            <div className="metric">
              <span className="metric-label">Success Rate:</span>
              <span className="metric-value">{(metrics.overallSuccessRate! * 100).toFixed(1)}%</span>
            </div>
          </>
        )}
      </div>

      <div className="nav-footer">
        <p>API Status: 🟢 Online</p>
        <p>Version: 1.0.0</p>
      </div>
    </nav>
  );
};
