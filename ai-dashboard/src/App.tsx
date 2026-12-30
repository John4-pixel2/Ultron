import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Link } from 'react-router-dom';
import { AgentDashboard } from './components/AgentDashboard';
import { OrchestratorChat } from './components/OrchestratorChat';
import { Analytics } from './components/Analytics';
import { HallOfAgents } from './components/HallOfAgents';
import { Navigation } from './components/Navigation';
import './App.css';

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

const App: React.FC = () => {
  const [agents, setAgents] = useState<Agent[]>([]);
  const [metrics, setMetrics] = useState<SystemMetrics | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // AI API Configuration
  const AI_API_URL = process.env.REACT_APP_AI_API_URL || 'http://localhost:8000/api';
  const REPLIT_API_URL = process.env.REACT_APP_REPLIT_API_URL || 'https://your-replit-app.repl.co';

  useEffect(() => {
    fetchSystemData();
    const interval = setInterval(fetchSystemData, 5000); // Auto-refresh every 5 seconds
    return () => clearInterval(interval);
  }, []);

  const fetchSystemData = async () => {
    try {
      setLoading(true);
      setError(null);

      // Fetch from local AI API or Replit fallback
      const response = await fetch(`${AI_API_URL}/system/status`);

      if (!response.ok) {
        throw new Error('API not available, using mock data');
      }

      const data = await response.json();
      setAgents(data.agents || []);
      setMetrics(data.metrics || null);
    } catch (err) {
      console.log('Using mock data - API not available');
      // Fallback to mock data when API is not available
      setAgents(getMockAgents());
      setMetrics(getMockMetrics());
      setError('Using demo data - AI API not connected');
    } finally {
      setLoading(false);
    }
  };

  const getMockAgents = (): Agent[] => [
    {
      id: 'orchestrator',
      name: 'AI Orchestrator',
      status: 'active',
      tasksCompleted: 142,
      avgResponseTime: 1.2,
      successRate: 0.95,
      capabilities: ['Task Coordination', 'Agent Management', 'Workflow Orchestration']
    },
    {
      id: 'security_agent',
      name: 'Security Agent',
      status: 'active',
      tasksCompleted: 89,
      avgResponseTime: 0.8,
      successRate: 0.98,
      capabilities: ['Security Analysis', 'Threat Detection', 'Compliance Checking']
    },
    {
      id: 'developer_agent',
      name: 'Developer Agent',
      status: 'active',
      tasksCompleted: 234,
      avgResponseTime: 2.1,
      successRate: 0.92,
      capabilities: ['Code Generation', 'System Architecture', 'Debugging']
    },
    {
      id: 'analyst_agent',
      name: 'Business Analyst',
      status: 'idle',
      tasksCompleted: 67,
      avgResponseTime: 1.5,
      successRate: 0.94,
      capabilities: ['Data Analysis', 'Business Intelligence', 'Reporting']
    },
    {
      id: 'chatbot_agent',
      name: 'Secure Chatbot',
      status: 'active',
      tasksCompleted: 456,
      avgResponseTime: 0.5,
      successRate: 0.97,
      capabilities: ['Customer Support', 'Natural Language', 'Security Screening']
    }
  ];

  const getMockMetrics = (): SystemMetrics => ({
    totalTasks: 988,
    avgResponseTime: 1.22,
    overallSuccessRate: 0.95,
    systemUptime: 0.999,
    memoryUsage: 0.67,
    cpuUsage: 0.45,
    activeConversations: 23,
    dailyRequests: 1456
  });

  const handleAIRequest = async (prompt: string, agentType?: string): Promise<string> => {
    try {
      // Try local AI API first
      const response = await fetch(`${AI_API_URL}/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ prompt, agent_type: agentType })
      });

      if (response.ok) {
        const data = await response.json();
        return data.response;
      }
    } catch (err) {
      console.log('Local API failed, trying Replit...');
    }

    // Fallback to Replit API
    try {
      const response = await fetch(`${REPLIT_API_URL}/api/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ prompt, agent_type: agentType })
      });

      if (response.ok) {
        const data = await response.json();
        return data.response;
      }
    } catch (err) {
      console.log('Replit API failed, using mock response...');
    }

    // Final fallback - mock AI response
    return `🤖 AI Response to "${prompt}":\n\nI've processed your request using ${agentType || 'AI Orchestrator'}.\n\n✅ Task analysis complete\n📊 Results prepared\n🚀 Ready for implementation\n\nThis is a demo response. Connect to AI API for real responses.`;
  };

  if (loading && agents.length === 0) {
    return (
      <div className="loading-container">
        <div className="loading-spinner">🤖</div>
        <h2>Initializing AI Production Dashboard...</h2>
        <p>Connecting to AI systems...</p>
      </div>
    );
  }

  return (
    <Router>
      <div className="app">
        <Navigation agents={agents} metrics={metrics} />

        {error && (
          <div className="alert alert-warning">
            ⚠️ {error}
          </div>
        )}

        <main className="main-content">
          <Routes>
            <Route
              path="/"
              element={<AgentDashboard agents={agents} metrics={metrics} onAIRequest={handleAIRequest} />}
            />
            <Route
              path="/orchestrator"
              element={<OrchestratorChat onAIRequest={handleAIRequest} />}
            />
            <Route
              path="/agents"
              element={<HallOfAgents agents={agents} onAIRequest={handleAIRequest} />}
            />
            <Route
              path="/analytics"
              element={<Analytics agents={agents} metrics={metrics} />}
            />
          </Routes>
        </main>

        <footer className="app-footer">
          <p>🤖 AI Production Dashboard | Status: {loading ? 'Loading...' : 'Operational'}</p>
          <p>Last Updated: {new Date().toLocaleString()}</p>
        </footer>
      </div>
    </Router>
  );
};

export default App;
