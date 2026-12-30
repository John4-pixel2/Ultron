import React, { useState } from 'react';
import './AgentDashboard.css';

interface Agent {
  id: string;
  name: string;
  status: 'active' | 'idle' | 'error';
  tasksCompleted: number;
  avgResponseTime: number;
  successRate: number;
  capabilities: string[];
}

interface SystemMetrics {
  totalTasks: number;
  avgResponseTime: number;
  overallSuccessRate: number;
  systemUptime: number;
  memoryUsage: number;
  cpuUsage: number;
  activeConversations: number;
  dailyRequests: number;
}

interface AgentDashboardProps {
  agents: Agent[];
  metrics: SystemMetrics | null;
  onAIRequest: (prompt: string, agentType?: string) => Promise<string>;
}

export const AgentDashboard: React.FC<AgentDashboardProps> = ({ agents, metrics, onAIRequest }) => {
  const [aiPrompt, setAiPrompt] = useState('');
  const [aiResponse, setAiResponse] = useState('');
  const [selectedAgent, setSelectedAgent] = useState<string>('orchestrator');
  const [loading, setLoading] = useState(false);

  const handleAIRequest = async () => {
    if (!aiPrompt.trim()) return;

    setLoading(true);
    try {
      const response = await onAIRequest(aiPrompt, selectedAgent);
      setAiResponse(response);
    } catch (error) {
      setAiResponse('❌ Error: Failed to get AI response');
    } finally {
      setLoading(false);
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'active': return '#10b981';
      case 'idle': return '#f59e0b';
      case 'error': return '#ef4444';
      default: return '#6b7280';
    }
  };

  return (
    <div className="agent-dashboard">
      <div className="dashboard-header">
        <h2>🏠 AI Production Dashboard</h2>
        <p>Real-time monitoring and control of your AI agent ecosystem</p>
      </div>

      {/* Key Metrics */}
      <div className="metrics-grid">
        <div className="metric-card">
          <h3>🤖 Active Agents</h3>
          <div className="metric-value">
            {agents.filter(a => a.status === 'active').length}/{agents.length}
          </div>
        </div>
        <div className="metric-card">
          <h3>📊 Total Tasks</h3>
          <div className="metric-value">{metrics?.totalTasks || 0}</div>
        </div>
        <div className="metric-card">
          <h3>⚡ Avg Response</h3>
          <div className="metric-value">{metrics?.avgResponseTime?.toFixed(1)}s</div>
        </div>
        <div className="metric-card">
          <h3>✅ Success Rate</h3>
          <div className="metric-value">{((metrics?.overallSuccessRate || 0) * 100).toFixed(1)}%</div>
        </div>
      </div>

      {/* Agent Status Grid */}
      <div className="agents-section">
        <h3>🤖 Agent Status</h3>
        <div className="agents-grid">
          {agents.map((agent) => (
            <div key={agent.id} className="agent-card">
              <div className="agent-header">
                <h4>{agent.name}</h4>
                <div
                  className="status-indicator"
                  style={{ backgroundColor: getStatusColor(agent.status) }}
                >
                  {agent.status.toUpperCase()}
                </div>
              </div>
              <div className="agent-stats">
                <div className="stat">
                  <span className="stat-label">Tasks:</span>
                  <span className="stat-value">{agent.tasksCompleted}</span>
                </div>
                <div className="stat">
                  <span className="stat-label">Response:</span>
                  <span className="stat-value">{agent.avgResponseTime}s</span>
                </div>
                <div className="stat">
                  <span className="stat-label">Success:</span>
                  <span className="stat-value">{(agent.successRate * 100).toFixed(1)}%</span>
                </div>
              </div>
              <div className="agent-capabilities">
                <h5>Capabilities:</h5>
                <div className="capabilities-list">
                  {agent.capabilities.map((cap, index) => (
                    <span key={index} className="capability-tag">{cap}</span>
                  ))}
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* AI Interaction Panel */}
      <div className="ai-interaction">
        <h3>🤖 AI Agent Interaction</h3>
        <div className="interaction-panel">
          <div className="input-section">
            <div className="agent-selector">
              <label>Select Agent:</label>
              <select
                value={selectedAgent}
                onChange={(e) => setSelectedAgent(e.target.value)}
              >
                {agents.map((agent) => (
                  <option key={agent.id} value={agent.id}>
                    {agent.name}
                  </option>
                ))}
              </select>
            </div>
            <textarea
              value={aiPrompt}
              onChange={(e) => setAiPrompt(e.target.value)}
              placeholder="Enter your prompt for the AI agent..."
              rows={4}
            />
            <button
              onClick={handleAIRequest}
              disabled={loading || !aiPrompt.trim()}
              className="ai-request-btn"
            >
              {loading ? '🔄 Processing...' : '🚀 Send Request'}
            </button>
          </div>

          {aiResponse && (
            <div className="response-section">
              <h4>AI Response:</h4>
              <div className="ai-response">
                {aiResponse.split('\n').map((line, index) => (
                  <div key={index}>{line}</div>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
