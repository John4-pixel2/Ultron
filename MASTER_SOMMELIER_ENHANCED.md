# 🍷 Master Sommelier Enhanced System - Complete Documentation

## 🚀 Overview

Das **Master Sommelier Enhanced System** ist eine vollständig integrierte, production-ready AI-Orchestrierungsplattform mit folgenden Hauptfunktionen:

1. **🐝 Optimiertes /swarm Command System** mit Natural Language Processing
2. **❓ QnA-Simulator** mit Real-Time Validation und Trust Scoring
3. **📊 Dynamic Metrics Dashboard** mit Predictive Analytics
4. **🔒 Security Enhancement** mit RLS, JWT, und Automated Scanning

---

## ✨ Features

### 1. /swarm Befehls-Optimierung

**Natural Language Understanding:**
```python
# Deutsch
"Erstelle einen Swarm für Banking App Security"

# English
"Create swarm to analyze payment vulnerabilities"

# Structured
"/swarm create banking security high_priority"
```

**Agent-Switching Fix:**
- `/ask John` triggert nicht mehr den Sommelier
- Agent-Locking verhindert Konflikte
- Parallel-Execution ohne Race Conditions

**API Endpoint:**
```bash
POST /api/swarm/execute
{
  "command": "Create swarm for UI optimization",
  "priority": "high"
}
```

---

### 2. QnA-Simulator mit Validation

**Dynamic Question Generation:**
- 4 Schwierigkeitsstufen (Basic → Expert)
- 5 Kategorien (Technical, Security, Architecture, etc.)
- Context-aware Fragen basierend auf Projekt-State

**Real-Time Validation Scores:**
```json
{
  "validation_score": 85.5,
  "trust_score": 88.2,
  "accuracy_score": 82.3,
  "confidence": 0.87,
  "matched_keywords": ["REST API", "authentication"],
  "missing_keywords": ["security"],
  "red_flags": []
}
```

**Multi-Language Support:**
- Fragen in DE/EN
- Feedback in beiden Sprachen
- Automatische Spracherkennung

**API Endpoints:**
```bash
# Session starten
POST /api/qna/session/start
{
  "num_questions": 5,
  "difficulty": "intermediate",
  "category": "security"
}

# Antwort einreichen
POST /api/qna/session/answer
{
  "session_id": "session_123",
  "question_id": "q_123",
  "answer_text": "Your answer here",
  "language": "en"
}

# Session beenden
GET /api/qna/session/{session_id}/end
```

---

### 3. Dynamic Metrics Dashboard

**Live Metrics:**
- 📊 Trust Score (0-100%)
- 🎯 Accuracy (0-100%)
- ⚡ Response Time (ms)
- ✅ Success Rate (%)
- 💚 System Health (%)

**Predictive Analytics:**
```json
{
  "metric_type": "trust_score",
  "current_value": 85.0,
  "predicted_value": 87.5,
  "prediction_time": "2026-03-23T15:30:00",
  "confidence": 0.92,
  "trend_direction": "up",
  "analysis": "📈 Trending upward: 85.0 → 87.5 (+2.9%)"
}
```

**Alert System:**
- 🔴 Critical Alerts (< 50% Trust Score)
- 🟡 Warnings (< 70% Trust Score)
- 🟢 Healthy Status
- Real-time Notifications

**Futuristic UI:**
- Dark Mode mit Gradient-Effekten
- Live-Indicator (pulsierend)
- Responsive Design
- Auto-Refresh (5s)

**API Endpoints:**
```bash
# Dashboard Daten (JSON)
GET /api/metrics/dashboard

# Dashboard HTML (Futuristic UI)
GET /api/metrics/dashboard/html

# Live Metrics
GET /api/metrics/live

# Alerts
GET /api/metrics/alerts
POST /api/metrics/alerts/{alert_id}/resolve
```

---

### 4. Security Enhancement

**Row Level Security (RLS):**
```sql
-- Auto-generierte PostgreSQL Policies
CREATE POLICY users_read_admin
ON users
FOR SELECT
TO admin
USING (TRUE);

CREATE POLICY users_read_developer
ON users
FOR SELECT
TO developer
USING (user_id = current_user_id OR is_public = TRUE);
```

**JWT Authentication:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "Bearer",
  "expires_in": 3600
}
```

**Role-Based Access Control:**
| Role      | Permissions                           |
|-----------|---------------------------------------|
| Admin     | READ, WRITE, DELETE, EXECUTE, ADMIN   |
| Developer | READ, WRITE, EXECUTE                  |
| Analyst   | READ                                  |
| Viewer    | READ (limited)                        |
| Guest     | None                                  |

**Automated Security Scans:**
- 📁 File Permission Analysis
- 📦 Dependency Vulnerability Scanning
- 🔐 Sensitive Data Exposure Detection
- ⚠️ Security Best Practice Validation

**Audit Logging:**
```json
{
  "id": "audit_123",
  "timestamp": "2026-03-23T14:30:00Z",
  "user_id": "user_123",
  "action": "execute_swarm",
  "resource": "swarm",
  "details": {"command": "Create banking security swarm"},
  "ip_address": "192.168.1.1",
  "success": true
}
```

**API Endpoints:**
```bash
# Login
POST /api/auth/login
{
  "username": "admin",
  "password": "password"
}

# Create User (Admin only)
POST /api/auth/users
{
  "username": "newuser",
  "email": "user@example.com",
  "role": "developer"
}

# Security Scan
GET /api/security/scan

# Audit Log
GET /api/security/audit-log?limit=100

# RLS SQL Generation
GET /api/security/rls-sql
```

---

## 🛠️ Installation & Setup

### Quick Start (Docker)

```bash
# 1. Clone Repository
git clone <repo-url>
cd PythonProject10

# 2. Environment Variables
cp .env.example .env
# Edit .env with your API keys

# 3. Start with Docker Compose
docker-compose -f docker-compose.master_sommelier.yml up -d

# 4. Check Status
curl http://localhost:8000/health
```

### Manual Setup

```bash
# 1. Create Virtual Environment
python3.9 -m venv venv
source venv/bin/activate  # Linux/Mac
# oder: venv\Scripts\activate  # Windows

# 2. Install Dependencies
pip install -r requirements_master_sommelier.txt

# 3. Environment Variables
export JWT_SECRET_KEY="your-secret-key"
export OPENAI_API_KEY="sk-..."

# 4. Run API
python src/api/master_sommelier_api.py

# 5. Open Browser
# API Docs: http://localhost:8000/api/docs
# Dashboard: http://localhost:8000/api/metrics/dashboard/html
```

---

## 📚 API Documentation

### Base URL
```
http://localhost:8000
```

### Authentication Flow

1. **Login:**
```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "password"}'
```

Response:
```json
{
  "user": {...},
  "access_token": "eyJhbG...",
  "refresh_token": "eyJhbG...",
  "token_type": "Bearer"
}
```

2. **Authenticated Request:**
```bash
curl -X POST http://localhost:8000/api/swarm/execute \
  -H "Authorization: Bearer eyJhbG..." \
  -H "Content-Type: application/json" \
  -d '{"command": "Create swarm for security"}'
```

### Complete API Endpoints

| Method | Endpoint                          | Description                    |
|--------|-----------------------------------|--------------------------------|
| GET    | /                                 | Landing Page                   |
| GET    | /health                           | Health Check                   |
| GET    | /api/docs                         | Swagger UI                     |
| GET    | /api/redoc                        | ReDoc UI                       |
| POST   | /api/auth/login                   | User Login                     |
| POST   | /api/auth/users                   | Create User (Admin)            |
| POST   | /api/swarm/execute                | Execute Swarm Command          |
| GET    | /api/swarm/status                 | Get Swarm Status               |
| POST   | /api/qna/session/start            | Start QnA Session              |
| POST   | /api/qna/session/answer           | Submit Answer                  |
| GET    | /api/qna/session/{id}/end         | End Session                    |
| GET    | /api/metrics/dashboard            | Dashboard Data (JSON)          |
| GET    | /api/metrics/dashboard/html       | Dashboard (HTML)               |
| GET    | /api/metrics/live                 | Live Metrics                   |
| GET    | /api/metrics/alerts               | Active Alerts                  |
| POST   | /api/metrics/alerts/{id}/resolve  | Resolve Alert                  |
| GET    | /api/security/scan                | Run Security Scan              |
| GET    | /api/security/audit-log           | Get Audit Log                  |
| GET    | /api/security/rls-sql             | Generate RLS SQL               |
| GET    | /api/system/status                | System Status (No Auth)        |

---

## 🧪 Testing

### Run All Tests
```bash
pytest tests/integration/test_master_sommelier_system.py -v
```

### Test Coverage
```bash
pytest tests/ --cov=src --cov-report=html
```

### Individual Test Suites
```bash
# Swarm Command Tests
pytest tests/integration/test_master_sommelier_system.py::TestSwarmCommand -v

# QnA Tests
pytest tests/integration/test_master_sommelier_system.py::TestQnASimulator -v

# Metrics Tests
pytest tests/integration/test_master_sommelier_system.py::TestMetricsDashboard -v

# Security Tests
pytest tests/integration/test_master_sommelier_system.py::TestSecurity -v
```

---

## 🚀 Production Deployment

### Docker Production Setup

```bash
# 1. Set Production Environment Variables
export ENVIRONMENT=production
export JWT_SECRET_KEY=$(openssl rand -hex 32)
export POSTGRES_PASSWORD=$(openssl rand -hex 16)
export REDIS_PASSWORD=$(openssl rand -hex 16)

# 2. Deploy with Docker Compose
docker-compose -f docker-compose.master_sommelier.yml up -d

# 3. Check Logs
docker-compose -f docker-compose.master_sommelier.yml logs -f api

# 4. Scale API Instances
docker-compose -f docker-compose.master_sommelier.yml up -d --scale api=4
```

### PostgreSQL RLS Setup

```bash
# 1. Connect to Database
psql -h localhost -U sommelier -d master_sommelier

# 2. Get RLS SQL from API
curl -H "Authorization: Bearer YOUR_TOKEN" \
  http://localhost:8000/api/security/rls-sql > rls_policies.sql

# 3. Apply RLS Policies
psql -h localhost -U sommelier -d master_sommelier -f rls_policies.sql
```

### Monitoring

```bash
# Health Check
curl http://localhost:8000/health

# System Status
curl http://localhost:8000/api/system/status

# Metrics
curl -H "Authorization: Bearer TOKEN" \
  http://localhost:8000/api/metrics/dashboard

# Logs
docker logs master_sommelier_api -f
```

---

## 🔒 Security Best Practices

1. **Environment Variables:**
   - Never commit `.env` files
   - Use strong JWT secrets (32+ characters)
   - Rotate secrets regularly

2. **Database:**
   - Enable RLS on all user tables
   - Use strong passwords
   - Regular backups

3. **API:**
   - Always use HTTPS in production
   - Enable rate limiting
   - Implement CORS properly

4. **Audit:**
   - Monitor audit logs daily
   - Set up alerts for suspicious activity
   - Review security scan results

---

## 📊 Performance Optimization

### API Performance
- Workers: 4 (default) - adjust based on CPU cores
- Timeout: 30s for complex operations
- Connection Pool: 10 connections per worker

### Caching
- Redis for session management
- API response caching (configurable)
- Metrics aggregation caching

### Database
- Indexes on frequently queried columns
- Connection pooling (asyncpg)
- Query optimization

---

## 🐛 Troubleshooting

### Common Issues

**1. JWT Token Invalid:**
```bash
# Check token expiration
# Refresh token or re-login
```

**2. Database Connection Failed:**
```bash
# Check PostgreSQL is running
docker ps | grep postgres

# Check connection string
echo $DATABASE_URL
```

**3. Metrics Not Updating:**
```bash
# Restart dashboard monitoring
curl -X POST http://localhost:8000/api/metrics/restart
```

**4. Permission Denied:**
```bash
# Check user role and permissions
curl -H "Authorization: Bearer TOKEN" \
  http://localhost:8000/api/auth/me
```

---

## 📈 Roadmap

- [ ] WebSocket support für Live-Updates
- [ ] Multi-Tenant Support
- [ ] Advanced ML-Models für Predictions
- [ ] GraphQL API
- [ ] Mobile App Integration
- [ ] AI-powered Anomaly Detection
- [ ] Custom Alert Rules
- [ ] Integration mit Slack/Teams

---

## 🤝 Contributing

```bash
# 1. Fork Repository
# 2. Create Feature Branch
git checkout -b feature/amazing-feature

# 3. Commit Changes
git commit -m "Add amazing feature"

# 4. Push Branch
git push origin feature/amazing-feature

# 5. Open Pull Request
```

---

## 📄 License

MIT License - see LICENSE file for details

---

## 📞 Support

- 📧 Email: support@mastersommelier.ai
- 🐛 Issues: GitHub Issues
- 💬 Discord: [Join Server]

---

## ✅ Status

**Version:** 2.0.0  
**Status:** Production Ready ✅  
**Last Updated:** 2026-03-23

**Components Status:**
- ✅ /swarm Command System
- ✅ QnA Simulator
- ✅ Metrics Dashboard
- ✅ Security Enhancement
- ✅ FastAPI Integration
- ✅ Docker Setup
- ✅ Tests
- ✅ Documentation

---

🍷 **Master Sommelier Enhanced System** - Your AI Orchestration Platform
