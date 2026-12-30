#!/usr/bin/env python3
"""
Ultra-simple HTTP Dashboard - No dependencies, just Python stdlib
Fastest solution to get working dashboard
"""

import http.server
import socketserver
import json
import urllib.request
from datetime import datetime
import os
import sys
from pathlib import Path

# Import Master Sommelier AI
sys.path.insert(0, str(Path(__file__).parent))
try:
    from master_sommelier_ai import MasterSommelierAI
    AI_AVAILABLE = True
except ImportError:
    AI_AVAILABLE = False
    print("⚠️ Master Sommelier AI nicht verfügbar - nutze statische Analyse")

# Dashboard HTML as string
DASHBOARD_HTML = """<!DOCTYPE html>
<html lang="de">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>🍷 Master Sommelier Dashboard</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            color: #333;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
        }
        .header {
            background: rgba(255, 255, 255, 0.95);
            border-radius: 15px;
            padding: 30px;
            margin-bottom: 30px;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
            backdrop-filter: blur(10px);
        }
        .header h1 {
            color: #4a5568;
            font-size: 2.5rem;
            margin-bottom: 10px;
            display: flex;
            align-items: center;
            gap: 15px;
        }
        .header p {
            color: #718096;
            font-size: 1.1rem;
        }
        .services-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }
        .service-card {
            background: rgba(255, 255, 255, 0.95);
            border-radius: 15px;
            padding: 25px;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
            backdrop-filter: blur(10px);
            border-left: 5px solid #4299e1;
            transition: transform 0.3s ease, box-shadow 0.3s ease;
        }
        .service-card:hover {
            transform: translateY(-5px);
            box-shadow: 0 15px 40px rgba(0, 0, 0, 0.15);
        }
        .service-card h3 {
            color: #2d3748;
            font-size: 1.3rem;
            margin-bottom: 15px;
            display: flex;
            align-items: center;
            gap: 10px;
        }
        .status {
            display: inline-block;
            padding: 5px 12px;
            border-radius: 20px;
            font-size: 0.85rem;
            font-weight: 600;
            text-transform: uppercase;
        }
        .status.healthy { background: #48bb78; color: white; }
        .status.unhealthy { background: #f56565; color: white; }
        .status.unknown { background: #a0aec0; color: white; }
        .metrics {
            background: rgba(255, 255, 255, 0.95);
            border-radius: 15px;
            padding: 25px;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
            backdrop-filter: blur(10px);
        }
        .metrics h3 {
            color: #2d3748;
            font-size: 1.5rem;
            margin-bottom: 20px;
        }
        .metric-item {
            display: flex;
            justify-content: space-between;
            padding: 10px 0;
            border-bottom: 1px solid #e2e8f0;
        }
        .metric-item:last-child { border-bottom: none; }
        .metric-label { color: #4a5568; font-weight: 500; }
        .metric-value { color: #2d3748; font-weight: 600; }
        .refresh-btn {
            background: #4299e1;
            color: white;
            border: none;
            padding: 12px 24px;
            border-radius: 8px;
            cursor: pointer;
            font-size: 1rem;
            font-weight: 600;
            transition: background 0.3s ease;
        }
        .refresh-btn:hover { background: #3182ce; }
        .last-updated { color: #718096; font-size: 0.9rem; margin-top: 10px; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🍷 Master Sommelier Dashboard</h1>
            <p>AI Agency Multi-Agent System Status & Monitoring</p>
            <button class="refresh-btn" onclick="location.reload()">🔄 Refresh</button>
            <div class="last-updated">Last updated: <span id="timestamp"></span></div>
        </div>
        
        <div class="services-grid" id="services-container">
            <!-- Services will be dynamically inserted here -->
        </div>
        
        <div class="metrics">
            <h3>📊 System Metrics</h3>
            <div class="metric-item">
                <span class="metric-label">Total Services</span>
                <span class="metric-value">4</span>
            </div>
            <div class="metric-item">
                <span class="metric-label">Healthy Services</span>
                <span class="metric-value" id="healthy-count">1</span>
            </div>
            <div class="metric-item">
                <span class="metric-label">System Uptime</span>
                <span class="metric-value">Running</span>
            </div>
            <div class="metric-item">
                <span class="metric-label">Environment</span>
                <span class="metric-value">Development</span>
            </div>
            <div class="metric-item">
                <span class="metric-label">Python Version</span>
                <span class="metric-value">3.13</span>
            </div>
        </div>
        
        <div class="metrics" style="margin-top: 20px; border-left: 5px solid #9f7aea;">
            <h3>🍷 Master Sommelier Analysis</h3>
            <div class="metric-item">
                <span class="metric-label">🚨 Critical Issues</span>
                <span class="metric-value" style="color: #f56565;">2</span>
            </div>
            <div class="metric-item">
                <span class="metric-label">⚠️ Warnings</span>
                <span class="metric-value" style="color: #ed8936;">1</span>
            </div>
            <div class="metric-item">
                <span class="metric-label">💡 Recommendations</span>
                <span class="metric-value" style="color: #48bb78;">3</span>
            </div>
            <div class="metric-item">
                <span class="metric-label">🎯 Priority</span>
                <span class="metric-value" style="color: #e53e3e;">HIGH</span>
            </div>
        </div>
        
        <div style="background: rgba(159, 122, 234, 0.1); border-radius: 15px; padding: 25px; margin-top: 20px; border-left: 5px solid #9f7aea;">
            <h3 style="color: #553c9a; margin-bottom: 15px;">🍷 Master Sommelier Insights</h3>
            <div id="ai-insights">
                <!-- AI Insights werden hier dynamisch eingefügt -->
            </div>
        </div>
        
        <div style="background: rgba(99, 102, 241, 0.1); border-radius: 15px; padding: 25px; margin-top: 20px; border-left: 5px solid #6366f1;">
            <h3 style="color: #4c51bf; margin-bottom: 15px;">💬 Chat mit Master Sommelier</h3>
            
            <div style="display: flex; gap: 10px; margin-bottom: 15px;">
                <input type="text" id="chat-input" placeholder="Fragen Sie den Master Sommelier..." 
                       style="flex: 1; padding: 10px; border: 1px solid #6366f1; border-radius: 5px;">
                <button onclick="sendChatMessage()" 
                        style="padding: 10px 20px; background: #6366f1; color: white; border: none; border-radius: 5px; cursor: pointer;">
                    🍷 Fragen
                </button>
            </div>
            
            <div id="chat-messages" style="max-height: 300px; overflow-y: auto; border: 1px solid #e2e8f0; border-radius: 5px; padding: 10px;">
                <div style="color: #718096; text-align: center; padding: 20px;">
                    💬 Starten Sie eine Konversation mit dem Master Sommelier...
                </div>
            </div>
        </div>
    </div>
    
    <script>
        document.getElementById('timestamp').textContent = new Date().toLocaleString();
        setInterval(() => {
            document.getElementById('timestamp').textContent = new Date().toLocaleString();
        }, 1000);
        
        // AI Chat Functionality
        function sendChatMessage() {
            const input = document.getElementById('chat-input');
            const message = input.value.trim();
            
            if (!message) return;
            
            const messagesDiv = document.getElementById('chat-messages');
            
            // Add user message
            messagesDiv.innerHTML += `
                <div style="margin-bottom: 15px; padding: 10px; background: #e6fffa; border-radius: 8px; border-left: 3px solid #81e6d9;">
                    <strong>Sie:</strong> ${message}
                </div>
            `;
            
            // Clear input
            input.value = '';
            
            // Show typing indicator
            messagesDiv.innerHTML += `
                <div id="typing" style="margin-bottom: 15px; padding: 10px; color: #718096; font-style: italic;">
                    🍷 Master Sommelier tippt...
                </div>
            `;
            
            // Send to AI
            fetch('/api/chat', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({message: message})
            })
            .then(response => response.json())
            .then(data => {
                // Remove typing indicator
                const typing = document.getElementById('typing');
                if (typing) typing.remove();
                
                // Add AI response
                messagesDiv.innerHTML += `
                    <div style="margin-bottom: 15px; padding: 10px; background: #faf5ff; border-radius: 8px; border-left: 3px solid #9f7aea;">
                        <strong>🍷 Master Sommelier:</strong><br>
                        <div style="white-space: pre-line;">${data.response}</div>
                    </div>
                `;
                
                // Scroll to bottom
                messagesDiv.scrollTop = messagesDiv.scrollHeight;
            })
            .catch(error => {
                // Remove typing indicator
                const typing = document.getElementById('typing');
                if (typing) typing.remove();
                
                // Add error message
                messagesDiv.innerHTML += `
                    <div style="margin-bottom: 15px; padding: 10px; background: #fed7d7; border-radius: 8px; border-left: 3px solid #fc8181; color: #742a2a;">
                        <strong>❌ Fehler:</strong> ${error.message}
                    </div>
                `;
            });
        }
        
        // Enter key support
        document.getElementById('chat-input').addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                sendChatMessage();
            }
        });
        
        // Load AI insights on page load
        fetch('/api/insights')
            .then(response => response.json())
            .then(data => {
                const insightsDiv = document.getElementById('ai-insights');
                insightsDiv.innerHTML = data.html;
            })
            .catch(error => {
                console.error('Failed to load AI insights:', error);
            });
    </script>
</body>
</html>"""

class DashboardHandler(http.server.SimpleHTTPRequestHandler):
    def do_POST(self):
        """Handle POST requests for chat API"""
        if self.path == '/api/chat':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            
            # Get POST data with better error handling
            try:
                content_length = int(self.headers.get('Content-Length', 0))
                if content_length > 0:
                    post_data = self.rfile.read(content_length)
                    data = json.loads(post_data.decode('utf-8'))
                else:
                    data = {}
            except (ValueError, json.JSONDecodeError, UnicodeDecodeError) as e:
                self.wfile.write(json.dumps({
                    "response": f"❌ Fehler bei der Verarbeitung der Anfrage: {str(e)}"
                }).encode('utf-8'))
                return
            
            user_message = data.get('message', '')
            
            if AI_AVAILABLE:
                ai = MasterSommelierAI()
                response = ai.chat_response(user_message)
            else:
                response = f"🍷 Master Sommelier (Basic): Ihre Frage '{user_message}' wird bearbeitet. Bitte starten Sie die KI für erweiterte Funktionen."
            
            self.wfile.write(json.dumps({"response": response}).encode('utf-8'))
        else:
            self.send_error(404)
    
    def check_service(self, name, url, icon):
        """Check if service is healthy"""
        try:
            import urllib.request
            import time
            start = time.time()
            
            # Special handling for database services (use Docker instead of HTTP)
            if name in ["PostgreSQL", "Redis"]:
                import subprocess
                try:
                    service_name = 'postgres' if name == 'PostgreSQL' else name.lower()
                    result = subprocess.run(['docker', 'compose', 'ps', service_name], 
                                          capture_output=True, text=True, timeout=5)
                    if result.returncode == 0 and 'Up' in result.stdout:
                        return {
                            "name": name,
                            "status": "healthy",
                            "status_class": "healthy",
                            "response_time": round((time.time() - start) * 1000, 2),
                            "icon": icon,
                            "details": "Container running"
                        }
                    else:
                        return {
                            "name": name,
                            "status": "Container Down",
                            "status_class": "unhealthy",
                            "response_time": round((time.time() - start) * 1000, 2),
                            "icon": icon,
                            "details": "Container not running"
                        }
                except subprocess.TimeoutExpired:
                    return {
                        "name": name,
                        "status": "Timeout",
                        "status_class": "unhealthy",
                        "response_time": 5000,
                        "icon": icon,
                        "details": "Docker command timeout"
                    }
            
            # HTTP check for other services
            req = urllib.request.Request(url)
            with urllib.request.urlopen(req, timeout=3) as response:
                response_time = round((time.time() - start) * 1000, 2)
                if response.status == 200:
                    return {
                        "name": name,
                        "status": "healthy",
                        "status_class": "healthy",
                        "response_time": response_time,
                        "icon": icon,
                        "details": f"Response time: {response_time}ms"
                    }
                else:
                    return {
                        "name": name,
                        "status": f"HTTP {response.status}",
                        "status_class": "unhealthy",
                        "response_time": response_time,
                        "icon": icon,
                        "details": "Service responded with error"
                    }
        except Exception as e:
            return {
                "name": name,
                "status": "Unreachable",
                "status_class": "unhealthy",
                "response_time": 0,
                "icon": icon,
                "details": str(e)[:50]
            }

    def do_GET(self):
        if self.path == '/' or self.path == '/dashboard':
            # Check actual service health
            services = [
                self.check_service("PostgreSQL", "http://localhost:5433", "🗄️"),
                self.check_service("Redis", "http://localhost:6379", "⚡"),
                self.check_service("Weaviate", "http://localhost:8080/v1/.well-known/ready", "🔍"),
                {"name": "Dashboard", "status": "healthy", "status_class": "healthy", "response_time": 0, "icon": "📊", "details": "Running"}
            ]
            
            # Generate dynamic HTML
            html = DASHBOARD_HTML
            service_cards = ""
            for service in services:
                service_cards += f'''
            <div class="service-card">
                <h3>{service['icon']} {service['name']}</h3>
                <p><strong>Status:</strong> <span class="status {service['status_class']}">{service['status']}</span></p>
                <p><strong>URL:</strong> localhost:{5433 if service['name'] == 'PostgreSQL' else 6379 if service['name'] == 'Redis' else 8080 if service['name'] == 'Weaviate' else 9000}</p>
                <p><strong>Details:</strong> {service['details']}</p>
            </div>'''
            
            html = html.replace('<div class="services-grid" id="services-container">', '<div class="services-grid" id="services-container">' + service_cards)
            
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            self.wfile.write(html.encode('utf-8'))
        elif self.path == '/api/health':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            health_data = {
                "status": "healthy",
                "timestamp": datetime.now().isoformat(),
                "service": "quick_dashboard",
                "version": "1.0.0"
            }
            self.wfile.write(json.dumps(health_data).encode('utf-8'))
        elif self.path == '/api/metrics':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            metrics_data = {
                "timestamp": datetime.now().isoformat(),
                "services": [
                    {"name": "PostgreSQL", "status": "healthy"},
                    {"name": "Redis", "status": "healthy"},
                    {"name": "Weaviate", "status": "starting"},
                    {"name": "Dashboard", "status": "healthy"}
                ],
                "total_services": 4,
                "healthy_services": 3
            }
            self.wfile.write(json.dumps(metrics_data).encode('utf-8'))
        elif self.path == '/api/insights':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            
            if AI_AVAILABLE:
                ai = MasterSommelierAI()
                insights = ai.analyze_project_health()
                
                # Generate HTML for insights
                html = ""
                for insight in insights:
                    color = "#f56565" if insight["priority"] == "high" else "#ed8936"
                    html += f'''
                    <div style="background: {color}20; border: 1px solid {color}; color: #2d3748; padding: 15px; border-radius: 8px; margin-bottom: 15px;">
                        <strong>{insight['type'].title()}:</strong> {insight['title']}
                        <p style="margin: 5px 0;">{insight['description']}</p>
                        <p><strong>Confidence:</strong> {insight['confidence']:.2f} | <strong>Priority:</strong> {insight['priority'].upper()}</p>
                    </div>'''
                
                self.wfile.write(json.dumps({"html": html}).encode('utf-8'))
            else:
                # Fallback static insights
                html = '''
                <div style="background: #fed7d7; border: 1px solid #fc8181; color: #742a2a; padding: 15px; border-radius: 8px; margin-bottom: 15px;">
                    <strong>🚨 Critical:</strong> AI nicht verfügbar - nutze statische Analyse
                </div>'''
                self.wfile.write(json.dumps({"html": html}).encode('utf-8'))
                
        else:
            self.send_error(404)

def main():
    PORT = 9000
    print("🍷 Starting Ultra-Simple Dashboard...")
    print(f"📍 Access at: http://localhost:{PORT}")
    print(f"🔧 API Health: http://localhost:{PORT}/api/health")
    print(f"📊 API Metrics: http://localhost:{PORT}/api/metrics")
    print("⚡ No dependencies required - Pure Python!")
    
    with socketserver.TCPServer(("", PORT), DashboardHandler) as httpd:
        print(f"✅ Server running on port {PORT}")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n🛑 Server stopped")

if __name__ == "__main__":
    main()
