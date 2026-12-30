# main.py - Replit API Backend for AI Production Dashboard
import datetime
import json
import os
import uuid
from typing import Any, Dict, List

from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# Configuration
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "your-secret-key-here")
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "")

# Mock data storage
agents_db = {}
conversations_db = []
metrics_db = {}


# Initialize mock data
def initialize_mock_data():
    """Initialize with mock AI agents and data"""

    global agents_db, conversations_db, metrics_db

    # Mock agents
    agents_db = {
        "orchestrator": {
            "id": "orchestrator",
            "name": "AI Orchestrator",
            "status": "active",
            "tasks_completed": 142,
            "avg_response_time": 1.2,
            "success_rate": 0.95,
            "capabilities": [
                "Task Coordination",
                "Agent Management",
                "Workflow Orchestration",
            ],
            "last_active": datetime.datetime.now().isoformat(),
        },
        "security_agent": {
            "id": "security_agent",
            "name": "Security Agent",
            "status": "active",
            "tasks_completed": 89,
            "avg_response_time": 0.8,
            "success_rate": 0.98,
            "capabilities": [
                "Security Analysis",
                "Threat Detection",
                "Compliance Checking",
            ],
            "last_active": datetime.datetime.now().isoformat(),
        },
        "developer_agent": {
            "id": "developer_agent",
            "name": "Developer Agent",
            "status": "active",
            "tasks_completed": 234,
            "avg_response_time": 2.1,
            "success_rate": 0.92,
            "capabilities": ["Code Generation", "System Architecture", "Debugging"],
            "last_active": datetime.datetime.now().isoformat(),
        },
        "analyst_agent": {
            "id": "analyst_agent",
            "name": "Business Analyst",
            "status": "idle",
            "tasks_completed": 67,
            "avg_response_time": 1.5,
            "success_rate": 0.94,
            "capabilities": ["Data Analysis", "Business Intelligence", "Reporting"],
            "last_active": datetime.datetime.now().isoformat(),
        },
        "chatbot_agent": {
            "id": "chatbot_agent",
            "name": "Secure Chatbot",
            "status": "active",
            "tasks_completed": 456,
            "avg_response_time": 0.5,
            "success_rate": 0.97,
            "capabilities": [
                "Customer Support",
                "Natural Language",
                "Security Screening",
            ],
            "last_active": datetime.datetime.now().isoformat(),
        },
    }

    # Mock conversations
    conversations_db = [
        {
            "id": str(uuid.uuid4()),
            "user": "Manager",
            "agent": "Orchestrator",
            "topic": "System optimization",
            "timestamp": (
                datetime.datetime.now() - datetime.timedelta(minutes=10)
            ).isoformat(),
            "status": "completed",
        },
        {
            "id": str(uuid.uuid4()),
            "user": "Developer",
            "agent": "Security Agent",
            "topic": "Code review",
            "timestamp": (
                datetime.datetime.now() - datetime.timedelta(minutes=30)
            ).isoformat(),
            "status": "completed",
        },
        {
            "id": str(uuid.uuid4()),
            "user": "Customer",
            "agent": "Chatbot",
            "topic": "Account inquiry",
            "timestamp": (
                datetime.datetime.now() - datetime.timedelta(hours=2)
            ).isoformat(),
            "status": "completed",
        },
    ]

    # Mock metrics
    metrics_db = {
        "total_tasks": 988,
        "avg_response_time": 1.22,
        "overall_success_rate": 0.95,
        "system_uptime": 0.999,
        "memory_usage": 0.67,
        "cpu_usage": 0.45,
        "active_conversations": 23,
        "daily_requests": 1456,
        "last_updated": datetime.datetime.now().isoformat(),
    }


# Initialize data on startup
initialize_mock_data()


# AI Response Generation
def generate_ai_response(prompt: str, agent_type: str = "orchestrator") -> str:
    """Generate AI response based on prompt and agent type"""

    # Agent-specific response patterns
    agent_responses = {
        "orchestrator": {
            "prefix": "🤖 **AI Orchestrator Response:**",
            "patterns": [
                "I'll coordinate the appropriate agents to handle your request: '{prompt}'",
                "Analyzing your request for optimal agent allocation: '{prompt}'",
                "Coordinating multi-agent response for: '{prompt}'",
            ],
        },
        "security_agent": {
            "prefix": "🛡️ **Security Agent Response:**",
            "patterns": [
                "Security analysis for '{prompt}': No threats detected",
                "Compliance check for '{prompt}': All requirements met",
                "Security assessment for '{prompt}': Risk level LOW",
            ],
        },
        "developer_agent": {
            "prefix": "💻 **Developer Agent Response:**",
            "patterns": [
                "Code generation for '{prompt}': Implementation ready",
                "Architecture design for '{prompt}': Scalable solution prepared",
                "Debugging analysis for '{prompt}': Issues identified and solutions provided",
            ],
        },
        "analyst_agent": {
            "prefix": "📊 **Business Analyst Response:**",
            "patterns": [
                "Business analysis for '{prompt}': Insights generated",
                "Data analysis for '{prompt}': Trends identified",
                "Report generation for '{prompt}': Comprehensive analysis complete",
            ],
        },
        "chatbot_agent": {
            "prefix": "💬 **Chatbot Response:**",
            "patterns": [
                "Customer support for '{prompt}': Solution provided",
                "Natural language processing for '{prompt}': Understanding complete",
                "Assistance for '{prompt}': Help delivered",
            ],
        },
    }

    agent_config = agent_responses.get(agent_type, agent_responses["orchestrator"])

    # Select random pattern
    import random

    pattern = random.choice(agent_config["patterns"])

    # Build response
    response = f"{agent_config['prefix']}\n\n{pattern}\n\n"
    response += f"✅ **Status:** Processing complete\n"
    response += f"📊 **Confidence:** {random.randint(85, 98)}%\n"
    response += f"⚡ **Response Time:** {random.uniform(0.5, 2.5):.1f}s\n\n"
    response += f"🎯 **Next Steps:** Ready for implementation\n"
    response += f"📈 **Expected Impact:** High\n\n"
    response += f"🔄 **Follow-up:** Available for additional assistance"

    return response


# API Routes
@app.route("/")
def index():
    """Serve the API documentation"""
    return jsonify(
        {
            "name": "AI Production Dashboard API",
            "version": "1.0.0",
            "status": "running",
            "endpoints": {
                "GET /api/system/status": "Get system status and metrics",
                "GET /api/agents": "Get all agents",
                "GET /api/agents/<agent_id>": "Get specific agent",
                "POST /api/chat": "Send chat message to AI",
                "GET /api/conversations": "Get conversation history",
                "GET /api/health": "Health check",
            },
        }
    )


@app.route("/api/health")
def health_check():
    """Health check endpoint"""
    return jsonify(
        {
            "status": "healthy",
            "timestamp": datetime.datetime.now().isoformat(),
            "agents_count": len(agents_db),
            "conversations_count": len(conversations_db),
        }
    )


@app.route("/api/system/status")
def system_status():
    """Get system status and metrics"""
    # Update metrics with current timestamp
    metrics_db["last_updated"] = datetime.datetime.now().isoformat()

    return jsonify(
        {
            "agents": agents_db,
            "metrics": metrics_db,
            "conversations": conversations_db[-10:],  # Last 10 conversations
            "alerts": [
                {
                    "type": "info",
                    "message": "System performance optimal",
                    "timestamp": (
                        datetime.datetime.now() - datetime.timedelta(minutes=5)
                    ).isoformat(),
                },
                {
                    "type": "warning",
                    "message": "High memory usage detected",
                    "timestamp": (
                        datetime.datetime.now() - datetime.timedelta(minutes=15)
                    ).isoformat(),
                },
                {
                    "type": "success",
                    "message": "Security scan completed",
                    "timestamp": (
                        datetime.datetime.now() - datetime.timedelta(hours=1)
                    ).isoformat(),
                },
            ],
        }
    )


@app.route("/api/agents")
def get_agents():
    """Get all agents"""
    return jsonify(
        {
            "agents": list(agents_db.values()),
            "total": len(agents_db),
            "active": len([a for a in agents_db.values() if a["status"] == "active"]),
        }
    )


@app.route("/api/agents/<agent_id>")
def get_agent(agent_id):
    """Get specific agent"""
    agent = agents_db.get(agent_id)
    if not agent:
        return jsonify({"error": "Agent not found"}), 404

    return jsonify(agent)


@app.route("/api/chat", methods=["POST"])
def chat():
    """Chat with AI agents"""
    data = request.get_json()

    if not data or "prompt" not in data:
        return jsonify({"error": "Prompt is required"}), 400

    prompt = data["prompt"]
    agent_type = data.get("agent_type", "orchestrator")

    # Generate AI response
    response = generate_ai_response(prompt, agent_type)

    # Store conversation
    conversation = {
        "id": str(uuid.uuid4()),
        "user": "Web User",
        "agent": agent_type,
        "topic": prompt[:50] + "..." if len(prompt) > 50 else prompt,
        "timestamp": datetime.datetime.now().isoformat(),
        "status": "completed",
        "response": response,
    }

    conversations_db.append(conversation)

    # Update agent metrics
    if agent_type in agents_db:
        agents_db[agent_type]["tasks_completed"] += 1
        agents_db[agent_type]["last_active"] = datetime.datetime.now().isoformat()

    # Update system metrics
    metrics_db["total_tasks"] += 1
    metrics_db["active_conversations"] = len(
        [c for c in conversations_db if c["status"] == "completed"]
    )

    return jsonify(
        {
            "response": response,
            "agent_type": agent_type,
            "conversation_id": conversation["id"],
            "timestamp": conversation["timestamp"],
        }
    )


@app.route("/api/conversations")
def get_conversations():
    """Get conversation history"""
    limit = request.args.get("limit", 20, type=int)
    return jsonify(
        {"conversations": conversations_db[-limit:], "total": len(conversations_db)}
    )


@app.route("/api/analytics")
def get_analytics():
    """Get analytics data"""
    # Generate time series data
    hours = list(range(24))
    requests_data = [50 + i * 5 + (i % 3) * 20 for i in hours]
    response_times = [1.0 + 0.5 * (i % 4) for i in hours]

    return jsonify(
        {
            "hourly_requests": [
                {"hour": h, "requests": r} for h, r in zip(hours, requests_data)
            ],
            "response_times": [
                {"hour": h, "time": rt} for h, rt in zip(hours, response_times)
            ],
            "agent_performance": [
                {
                    "agent_id": agent_id,
                    "name": agent["name"],
                    "tasks": agent["tasks_completed"],
                    "success_rate": agent["success_rate"],
                    "avg_response_time": agent["avg_response_time"],
                }
                for agent_id, agent in agents_db.items()
            ],
            "system_metrics": metrics_db,
        }
    )


# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Endpoint not found"}), 404


@app.errorhandler(500)
def internal_error(error):
    return jsonify({"error": "Internal server error"}), 500


# Run the app
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
