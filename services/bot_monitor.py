"""
🎯 Proactive Monitoring Dashboard for Telegram Bot
Real-time web interface for developers to monitor bot activity
"""

import asyncio
import json
import os
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional
from dataclasses import dataclass, asdict
from collections import deque
import threading
import time

# Web framework
from aiohttp import web
import aiohttp


@dataclass
class BotEvent:
    """Single event in the bot's lifecycle"""
    timestamp: str
    event_type: str  # 'message', 'command', 'error', 'response', 'system'
    user_id: Optional[str]
    content: str
    metadata: Dict
    severity: str = 'info'  # 'info', 'warning', 'error', 'critical'


class BotMonitor:
    """
    🛰️ Central monitoring hub for the Telegram Bot
    Collects events, provides real-time dashboard, learns from patterns
    """
    
    def __init__(self, max_events: int = 1000):
        self.events: deque = deque(maxlen=max_events)
        self.error_patterns: Dict[str, int] = {}
        self.user_sessions: Dict[str, Dict] = {}
        self.metrics = {
            'total_messages': 0,
            'total_errors': 0,
            'avg_response_time': 0.0,
            'active_users': set(),
            'commands_used': {},
            'error_rate_5min': 0.0
        }
        self._lock = threading.Lock()
        self._learning_enabled = True
        
    def log_event(self, event_type: str, user_id: Optional[str] = None, 
                  content: str = "", metadata: Dict = None, 
                  severity: str = 'info'):
        """Log any bot event"""
        event = BotEvent(
            timestamp=datetime.now().isoformat(),
            event_type=event_type,
            user_id=str(user_id) if user_id else None,
            content=content[:500],  # Truncate long content
            metadata=metadata or {},
            severity=severity
        )
        
        with self._lock:
            self.events.append(event)
            self._update_metrics(event)
            
        # Auto-learn from errors
        if severity in ['error', 'critical'] and self._learning_enabled:
            self._learn_from_error(event)
            
        return event
    
    def _update_metrics(self, event: BotEvent):
        """Update real-time metrics"""
        self.metrics['total_messages'] += 1
        
        if event.user_id:
            self.metrics['active_users'].add(event.user_id)
            
        if event.event_type == 'error':
            self.metrics['total_errors'] += 1
            
        if event.event_type == 'command':
            cmd = event.metadata.get('command', 'unknown')
            self.metrics['commands_used'][cmd] = \
                self.metrics['commands_used'].get(cmd, 0) + 1
                
        # Calculate error rate for last 5 minutes
        recent_errors = sum(1 for e in self.events 
                          if e.event_type == 'error' 
                          and datetime.fromisoformat(e.timestamp) > datetime.now() - timedelta(minutes=5))
        self.metrics['error_rate_5min'] = recent_errors / max(len(self.events), 1) * 100
    
    def _learn_from_error(self, event: BotEvent):
        """🧠 Auto-learning: Extract patterns from errors"""
        error_key = f"{event.metadata.get('error_type', 'unknown')}:{event.content[:50]}"
        
        with self._lock:
            self.error_patterns[error_key] = self.error_patterns.get(error_key, 0) + 1
            
        # If same error happens 3+ times, flag for attention
        if self.error_patterns[error_key] >= 3:
            self.log_event(
                event_type='system',
                content=f"🚨 REPEATING ERROR DETECTED: {error_key}",
                severity='critical',
                metadata={'pattern_count': self.error_patterns[error_key], 'error_key': error_key}
            )
    
    def get_recent_events(self, n: int = 50, event_type: Optional[str] = None) -> List[Dict]:
        """Get recent events, optionally filtered by type"""
        events_list = list(self.events)
        if event_type:
            events_list = [e for e in events_list if e.event_type == event_type]
        return [asdict(e) for e in events_list[-n:]]
    
    def get_user_journey(self, user_id: str) -> List[Dict]:
        """Get complete interaction history for a user"""
        user_events = [e for e in self.events if e.user_id == str(user_id)]
        return [asdict(e) for e in user_events]
    
    def get_error_analysis(self) -> Dict:
        """🧠 AI: Analyze errors and suggest fixes"""
        with self._lock:
            patterns = dict(self.error_patterns)
            
        if not patterns:
            return {'status': 'no_errors', 'suggestions': []}
            
        # Sort by frequency
        sorted_patterns = sorted(patterns.items(), key=lambda x: x[1], reverse=True)
        
        suggestions = []
        for error_key, count in sorted_patterns[:5]:
            if count >= 3:
                suggestions.append({
                    'error': error_key,
                    'frequency': count,
                    'priority': 'HIGH' if count >= 5 else 'MEDIUM',
                    'action': self._generate_suggestion(error_key)
                })
                
        return {
            'status': 'analysis_complete',
            'total_unique_errors': len(patterns),
            'top_errors': sorted_patterns[:10],
            'suggestions': suggestions,
            'auto_fix_available': any(s['priority'] == 'HIGH' for s in suggestions)
        }
    
    def _generate_suggestion(self, error_key: str) -> str:
        """Generate human-readable suggestion based on error pattern"""
        if 'AttributeError' in error_key:
            return "Check object attributes before accessing - add hasattr() checks"
        elif 'Timeout' in error_key:
            return "Increase timeout or add retry logic with exponential backoff"
        elif 'KeyError' in error_key:
            return "Use .get() method with default values for dictionary access"
        elif 'ImportError' in error_key:
            return "Verify dependencies installed and import paths correct"
        elif 'Connection' in error_key:
            return "Check network connectivity and API endpoint availability"
        else:
            return "Review error logs and add defensive error handling"
    
    def export_learning_data(self, filepath: str = None):
        """Export all learning data for analysis"""
        if not filepath:
            filepath = f"data/learning/learning_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            
        Path(filepath).parent.mkdir(parents=True, exist_ok=True)
        
        data = {
            'exported_at': datetime.now().isoformat(),
            'total_events': len(self.events),
            'error_patterns': self.error_patterns,
            'metrics': {
                **self.metrics,
                'active_users': list(self.metrics['active_users'])
            },
            'recent_errors': self.get_recent_events(100, 'error'),
            'command_stats': self.metrics['commands_used'],
            'suggestions': self.get_error_analysis()
        }
        
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)
            
        return filepath


# Global monitor instance
bot_monitor = BotMonitor()


# Web Dashboard Server
async def dashboard_handler(request):
    """Serve the monitoring dashboard"""
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>🛰️ Bot Monitor Dashboard</title>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <style>
            * { margin: 0; padding: 0; box-sizing: border-box; }
            body {
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
                background: #1a1a2e;
                color: #eee;
                padding: 20px;
            }
            .header {
                text-align: center;
                margin-bottom: 30px;
                padding: 20px;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                border-radius: 15px;
            }
            .header h1 { font-size: 2em; margin-bottom: 10px; }
            .metrics {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
                gap: 15px;
                margin-bottom: 30px;
            }
            .metric-card {
                background: #16213e;
                padding: 20px;
                border-radius: 10px;
                border-left: 4px solid #667eea;
            }
            .metric-card.error { border-left-color: #e74c3c; }
            .metric-card.success { border-left-color: #2ecc71; }
            .metric-value { font-size: 2em; font-weight: bold; color: #667eea; }
            .metric-label { color: #888; font-size: 0.9em; }
            .section {
                background: #16213e;
                border-radius: 10px;
                padding: 20px;
                margin-bottom: 20px;
            }
            .section h2 { 
                margin-bottom: 15px; 
                color: #667eea;
                display: flex;
                align-items: center;
                gap: 10px;
            }
            .event-item {
                padding: 10px;
                border-bottom: 1px solid #333;
                font-family: monospace;
                font-size: 0.85em;
            }
            .event-item:last-child { border-bottom: none; }
            .event-error { color: #e74c3c; }
            .event-warning { color: #f39c12; }
            .event-info { color: #3498db; }
            .event-success { color: #2ecc71; }
            .timestamp { color: #666; font-size: 0.8em; }
            .badge {
                display: inline-block;
                padding: 2px 8px;
                border-radius: 12px;
                font-size: 0.75em;
                margin-left: 10px;
            }
            .badge-error { background: #e74c3c; }
            .badge-warning { background: #f39c12; }
            .badge-info { background: #3498db; }
            .refresh-btn {
                position: fixed;
                top: 20px;
                right: 20px;
                background: #667eea;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 25px;
                cursor: pointer;
                font-size: 1em;
            }
            .suggestion-box {
                background: #0f3460;
                border-left: 4px solid #f39c12;
                padding: 15px;
                margin: 10px 0;
                border-radius: 5px;
            }
            .suggestion-box.high {
                border-left-color: #e74c3c;
                background: #2c0b0e;
            }
            .live-indicator {
                display: inline-block;
                width: 10px;
                height: 10px;
                background: #2ecc71;
                border-radius: 50%;
                animation: pulse 2s infinite;
                margin-right: 8px;
            }
            @keyframes pulse {
                0%, 100% { opacity: 1; }
                50% { opacity: 0.5; }
            }
            .auto-refresh {
                color: #888;
                font-size: 0.8em;
                text-align: center;
                margin-top: 10px;
            }
        </style>
    </head>
    <body>
        <button class="refresh-btn" onclick="location.reload()">🔄 Refresh</button>
        
        <div class="header">
            <h1>🛰️ Telegram Bot Monitor</h1>
            <p>Real-time monitoring & AI-powered insights</p>
            <div style="margin-top: 15px;">
                <span class="live-indicator"></span>
                <span style="color: #2ecc71;">LIVE</span>
                <span style="margin-left: 20px; color: #888;">Updated: """ + datetime.now().strftime('%H:%M:%S') + """</span>
            </div>
        </div>
        
        <div class="metrics">
            <div class="metric-card">
                <div class="metric-value">""" + str(len(bot_monitor.metrics['active_users'])) + """</div>
                <div class="metric-label">Active Users</div>
            </div>
            <div class="metric-card">
                <div class="metric-value">""" + str(bot_monitor.metrics['total_messages']) + """</div>
                <div class="metric-label">Total Messages</div>
            </div>
            <div class="metric-card" id="error-card">
                <div class="metric-value" style="color: #e74c3c;">""" + str(bot_monitor.metrics['total_errors']) + """</div>
                <div class="metric-label">Errors (""" + f"{bot_monitor.metrics['error_rate_5min']:.1f}" + """% 5min)</div>
            </div>
            <div class="metric-card success">
                <div class="metric-value" style="color: #2ecc71;">""" + str(len([e for e in bot_monitor.events if e.event_type == 'command'])) + """</div>
                <div class="metric-label">Commands Executed</div>
            </div>
        </div>
        
        <div class="section">
            <h2>🧠 AI Insights & Suggestions</h2>
            <div id="ai-suggestions">
                Loading...
            </div>
        </div>
        
        <div class="section">
            <h2>📊 Recent Events (Last 20)</h2>
            <div id="events">
    """
    
    # Add events
    for event in list(bot_monitor.events)[-20:]:
        event_class = f"event-{event.severity}"
        badge = f'<span class="badge badge-{event.severity}">{event.severity.upper()}</span>'
        html += f"""
                <div class="event-item {event_class}">
                    <span class="timestamp">{event.timestamp.split('T')[1][:8]}</span>
                    <strong>[{event.event_type.upper()}]</strong>
                    {badge}
                    <br>
                    User: {event.user_id or 'N/A'} | {event.content[:80]}...
                </div>
        """
    
    html += """
            </div>
        </div>
        
        <div class="section">
            <h2>📈 Command Usage Stats</h2>
            <div id="command-stats">
    """
    
    # Add command stats
    for cmd, count in sorted(bot_monitor.metrics['commands_used'].items(), 
                              key=lambda x: x[1], reverse=True)[:10]:
        html += f"<div class='event-item'>/{cmd}: <strong>{count}</strong> uses</div>"
    
    html += """
            </div>
        </div>
        
        <div class="section">
            <h2>🔥 Top Error Patterns</h2>
            <div id="error-patterns">
    """
    
    # Add error patterns
    for error_key, count in sorted(bot_monitor.error_patterns.items(), 
                                  key=lambda x: x[1], reverse=True)[:5]:
        priority = "HIGH" if count >= 5 else "MEDIUM" if count >= 3 else "LOW"
        html += f"""
            <div class="event-item event-error">
                <strong>{priority}</strong> | Count: {count}<br>
                <small>{error_key[:100]}...</small>
            </div>
        """
    
    html += """
            </div>
        </div>
        
        <p class="auto-refresh">🔄 Auto-refresh every 5 seconds | 
        <a href="/api/export" style="color: #667eea;">📥 Export Learning Data</a></p>
        
        <script>
            // Auto-refresh every 5 seconds
            setInterval(() => {
                fetch('/api/suggestions')
                    .then(r => r.json())
                    .then(data => {
                        const container = document.getElementById('ai-suggestions');
                        if (data.suggestions && data.suggestions.length > 0) {
                            container.innerHTML = data.suggestions.map(s => `
                                <div class="suggestion-box ${s.priority.toLowerCase()}">
                                    <strong>🚨 ${s.priority}:</strong> ${s.error.substring(0, 50)}...<br>
                                    <em>💡 ${s.action}</em>
                                </div>
                            `).join('');
                        } else {
                            container.innerHTML = '<p style="color: #2ecc71;">✅ No critical issues detected</p>';
                        }
                    });
            }, 5000);
            
            // Initial load
            fetch('/api/suggestions')
                .then(r => r.json())
                .then(data => {
                    const container = document.getElementById('ai-suggestions');
                    if (data.suggestions && data.suggestions.length > 0) {
                        container.innerHTML = data.suggestions.map(s => `
                            <div class="suggestion-box ${s.priority.toLowerCase()}">
                                <strong>🚨 ${s.priority}:</strong> ${s.error.substring(0, 50)}...<br>
                                <em>💡 ${s.action}</em>
                            </div>
                        `).join('');
                    } else {
                        container.innerHTML = '<p style="color: #2ecc71;">✅ No critical issues detected</p>';
                    }
                });
        </script>
    </body>
    </html>
    """
    
    return web.Response(text=html, content_type='text/html')


async def api_suggestions(request):
    """API endpoint for AI suggestions"""
    analysis = bot_monitor.get_error_analysis()
    return web.json_response(analysis)


async def api_export(request):
    """Export learning data"""
    filepath = bot_monitor.export_learning_data()
    return web.json_response({
        'status': 'exported',
        'filepath': filepath,
        'download_url': f'/download/{Path(filepath).name}'
    })


async def start_monitor_server(port: int = 8080):
    """Start the monitoring web server"""
    app = web.Application()
    app.router.add_get('/', dashboard_handler)
    app.router.add_get('/api/suggestions', api_suggestions)
    app.router.add_get('/api/export', api_export)
    
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, 'localhost', port)
    await site.start()
    
    print(f"🛰️ Monitor Dashboard running at http://localhost:{port}")
    return runner


# Convenience function for integration
def get_monitor():
    """Get the global monitor instance"""
    return bot_monitor


if __name__ == '__main__':
    # Test the dashboard
    asyncio.run(start_monitor_server())
