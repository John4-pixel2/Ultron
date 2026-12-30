// Dashboard API Integration - Real System Data
const API_BASE_URL = 'http://localhost:8000';

export async function getSystemOverview() {
  try {
    // Only fetch on client side
    if (typeof window === 'undefined') return null;

    const response = await fetch(`${API_BASE_URL}/api/dashboard/overview`, {
      mode: 'cors',
      headers: {
        'Content-Type': 'application/json',
      }
    });
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    return await response.json();
  } catch (error) {
    console.error('Failed to fetch system overview:', error);
    return null;
  }
}

export async function getAISystemsStatus() {
  try {
    // Only fetch on client side
    if (typeof window === 'undefined') return null;

    const response = await fetch(`${API_BASE_URL}/api/dashboard/ai-systems`, {
      mode: 'cors',
      headers: {
        'Content-Type': 'application/json',
      }
    });
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    return await response.json();
  } catch (error) {
    console.error('Failed to fetch AI systems status:', error);
    return null;
  }
}

export async function getRecentActivity() {
  try {
    // Only fetch on client side
    if (typeof window === 'undefined') return null;

    const response = await fetch(`${API_BASE_URL}/api/dashboard/activity`, {
      mode: 'cors',
      headers: {
        'Content-Type': 'application/json',
      }
    });
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    return await response.json();
  } catch (error) {
    console.error('Failed to fetch recent activity:', error);
    return null;
  }
}

export async function getPerformanceMetrics() {
  try {
    // Only fetch on client side
    if (typeof window === 'undefined') return null;

    const response = await fetch(`${API_BASE_URL}/api/dashboard/performance`, {
      mode: 'cors',
      headers: {
        'Content-Type': 'application/json',
      }
    });
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    return await response.json();
  } catch (error) {
    console.error('Failed to fetch performance metrics:', error);
    return null;
  }
}

// WebSocket for real-time updates
export function connectWebSocket(callback) {
  if (typeof window === 'undefined') return null;

  const ws = new WebSocket('ws://localhost:8000/ws/dashboard');

  ws.onopen = () => {
    console.log('Dashboard WebSocket connected');
  };

  ws.onmessage = (event) => {
    try {
      const data = JSON.parse(event.data);
      if (callback) callback(data);
    } catch (error) {
      console.error('WebSocket message error:', error);
    }
  };

  ws.onerror = (error) => {
    console.error('WebSocket error:', error);
  };

  ws.onclose = () => {
    console.log('WebSocket disconnected');
    // Auto-reconnect after 3 seconds
    setTimeout(() => connectWebSocket(callback), 3000);
  };

  return ws;
}

// Real-time status indicator
export function getWebSocketStatus() {
  return typeof window !== 'undefined' && window.dashboardWebSocket;
}
