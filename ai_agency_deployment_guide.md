# 🚀 AI Agency Deployment Guide

## 📋 Overview

This guide provides comprehensive instructions for deploying the complete AI Agency using Docker Compose. The system includes all specialized agents, monitoring, and infrastructure components.

## 🏗️ Architecture Overview

### Core Services
- **Agent Orchestrator**: Central coordination hub (Port 8000)
- **Technician Agent**: Environment setup specialist (Port 8001)
- **Harvester Agent**: External knowledge integration (Port 8002)
- **Swarm Coordinator**: Multi-agent management (Port 8003)
- **Computer Vision**: Image processing & OCR (Port 8004)
- **Banking Framework**: Financial services (Port 8005)
- **Dashboard Suite**: Streamlit monitoring (Port 8501)
- **Masterschool Automation**: Course automation (Port 8006)

### Infrastructure
- **PostgreSQL**: Primary database (Port 5432)
- **Redis**: Cache & message queue (Port 6379)
- **Weaviate**: Vector database (Port 8080)
- **Prometheus**: Metrics collection (Port 9090)
- **Grafana**: Visualization dashboard (Port 3000)
- **Nginx**: Reverse proxy (Ports 80, 443)
- **Backup Service**: Automated backups (Port 8007)

## 🚀 Quick Start

### Prerequisites
- Docker & Docker Compose installed
- Minimum 8GB RAM
- 20GB storage space
- Git for cloning repository

### 1. Clone Repository
```bash
git clone <repository-url>
cd ai-agency
```

### 2. Environment Configuration
```bash
# Copy environment template
cp .env.example .env

# Edit configuration
nano .env
```

### 3. Deploy AI Agency
```bash
# Build and start all services
docker-compose up -d

# Check service status
docker-compose ps

# View logs
docker-compose logs -f
```

### 4. Access Services
- **Main Dashboard**: http://localhost:8501
- **API Documentation**: http://localhost:8000/docs
- **Grafana Monitoring**: http://localhost:3000 (admin/admin123)
- **Prometheus Metrics**: http://localhost:9090

## 🔧 Configuration

### Environment Variables (.env)

#### Database Configuration
```bash
POSTGRES_DB=ai_agency
POSTGRES_USER=ai_agency
POSTGRES_PASSWORD=your_secure_password
DATABASE_URL=postgresql://ai_agency:your_secure_password@postgres:5432/ai_agency
```

#### API Keys
```bash
GROK_API_KEY=your_grok_api_key
OPENAI_API_KEY=your_openai_api_key
MASTERSCHOOL_JWT=your_masterschool_jwt_token
```

#### Security
```bash
JWT_SECRET=your_jwt_secret_key_here
SECRET_KEY=your_secret_key_here
```

#### Cloud Services (Optional)
```bash
AWS_ACCESS_KEY_ID=your_aws_access_key
AWS_SECRET_ACCESS_KEY=your_aws_secret_key
S3_BUCKET=ai-agency-backups
```

### Service Scaling

#### Individual Service Scaling
```bash
# Scale specific service
docker-compose up -d --scale technician_agent=3

# Scale all services
docker-compose up -d --scale agent_orchestrator=2 --scale swarm_coordinator=2
```

#### Resource Limits
Edit `docker-compose.yml` to add resource constraints:
```yaml
services:
  agent_orchestrator:
    deploy:
      resources:
        limits:
          cpus: '2.0'
          memory: 4G
        reservations:
          cpus: '1.0'
          memory: 2G
```

## 📊 Monitoring & Observability

### Prometheus Metrics

Access metrics at http://localhost:9090

Key metrics to monitor:
- `agent_tasks_total`: Number of tasks processed
- `agent_success_rate`: Success percentage
- `agent_response_time_seconds`: Response latency
- `system_memory_usage_bytes`: Memory consumption
- `system_cpu_usage_percent`: CPU utilization

### Grafana Dashboards

Access at http://localhost:3000 (admin/admin123)

Pre-configured dashboards:
- **AI Agency Overview**: System-wide metrics
- **Agent Performance**: Individual agent statistics
- **Infrastructure**: Database, Redis, system resources
- **Business Metrics**: Task completion, success rates

### Log Management

#### View Logs
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f agent_orchestrator

# Last 100 lines
docker-compose logs --tail=100 agent_orchestrator
```

#### Log Levels
Configure in `.env`:
```bash
LOG_LEVEL=INFO  # DEBUG, INFO, WARNING, ERROR, CRITICAL
```

## 🔒 Security Configuration

### SSL/TLS Setup

1. Generate SSL certificates:
```bash
mkdir -p nginx/ssl
openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
    -keyout nginx/ssl/key.pem \
    -out nginx/ssl/cert.pem
```

2. Uncomment HTTPS block in `nginx/nginx.conf`

3. Update environment:
```bash
SSL_CERT_PATH=/etc/nginx/ssl/cert.pem
SSL_KEY_PATH=/etc/nginx/ssl/key.pem
```

### Network Security

#### Firewall Configuration
```bash
# Allow only necessary ports
ufw allow 80/tcp
ufw allow 443/tcp
ufw allow 22/tcp
ufw enable
```

#### Access Control
Configure in `nginx/nginx.conf`:
- Rate limiting
- IP whitelisting for sensitive endpoints
- Security headers

### Authentication

#### JWT Configuration
```bash
JWT_SECRET=your_super_secret_jwt_key_here
ACCESS_TOKEN_EXPIRE_MINUTES=10080  # 7 days
```

#### API Key Management
```bash
GROK_API_KEY=your_grok_api_key
OPENAI_API_KEY=your_openai_api_key
```

## 🔄 Backup & Recovery

### Automated Backups

The backup service runs automatically based on `BACKUP_SCHEDULE`:
```bash
BACKUP_SCHEDULE=0 2 * * *  # Daily at 2 AM
```

#### Manual Backup
```bash
# Create backup
docker-compose exec backup_service python -c "
import subprocess
subprocess.run(['/app/backup.sh'], check=True)
"

# List backups
docker-compose exec backup_service ls -la /app/backups/
```

#### Restore Backup
```bash
# Copy backup to container
docker cp backup_file.tar.gz ai_agency_backup:/app/backups/

# Restore (custom script needed)
docker-compose exec backup_service python restore_backup.py backup_file.tar.gz
```

### Cloud Backup Integration

Configure AWS S3:
```bash
AWS_ACCESS_KEY_ID=your_aws_access_key
AWS_SECRET_ACCESS_KEY=your_aws_secret_key
S3_BUCKET=ai-agency-backups
```

## 🛠️ Maintenance

### Health Checks

All services include health checks. Monitor status:
```bash
# Check all services
docker-compose ps

# Detailed health status
docker-compose exec agent_orchestrator curl http://localhost:8000/health
```

### Updates

#### Update Images
```bash
# Pull latest images
docker-compose pull

# Recreate services
docker-compose up -d
```

#### Update Code
```bash
# Rebuild with latest code
docker-compose build --no-cache

# Restart services
docker-compose up -d
```

### Performance Tuning

#### Database Optimization
```bash
# Connect to PostgreSQL
docker-compose exec postgres psql -U ai_agency -d ai_agency

# Analyze performance
EXPLAIN ANALYZE SELECT * FROM audit_logs LIMIT 10;
```

#### Redis Optimization
```bash
# Connect to Redis
docker-compose exec redis redis-cli

# Monitor memory
INFO memory
```

## 🔧 Troubleshooting

### Common Issues

#### Service Won't Start
```bash
# Check logs
docker-compose logs service_name

# Check resource usage
docker stats

# Restart service
docker-compose restart service_name
```

#### Database Connection Issues
```bash
# Test connection
docker-compose exec agent_orchestrator python -c "
import psycopg2
conn = psycopg2.connect('postgresql://ai_agency:secure_password@postgres:5432/ai_agency')
print('Database connection successful')
"
```

#### High Memory Usage
```bash
# Monitor memory
docker stats

# Scale down services
docker-compose up -d --scale computer_vision=1
```

#### Network Issues
```bash
# Check network
docker network ls
docker network inspect ai_agency_ai_agency_net

# Recreate network
docker-compose down
docker network prune
docker-compose up -d
```

### Debug Mode

Enable debug logging:
```bash
LOG_LEVEL=DEBUG
```

Access debug endpoints:
- http://localhost:8000/debug
- http://localhost:8000/debug/agents

## 📈 Scaling

### Horizontal Scaling

#### Load Balancing
Nginx automatically load balances between service instances.

#### Service Scaling
```bash
# Scale specific services
docker-compose up -d --scale technician_agent=3 --scale harvester_agent=2
```

### Vertical Scaling

#### Resource Allocation
Edit `docker-compose.yml`:
```yaml
services:
  agent_orchestrator:
    deploy:
      resources:
        limits:
          cpus: '4.0'
          memory: 8G
```

#### Database Scaling
- Read replicas for PostgreSQL
- Redis clustering
- Weaviate clustering

## 🚀 Production Deployment

### Cloud Deployment

#### AWS ECS
1. Create ECS cluster
2. Push images to ECR
3. Deploy task definitions
4. Configure load balancer

#### Google Cloud Run
1. Build and push images
2. Deploy services individually
3. Configure networking

#### Azure Container Instances
1. Create container groups
2. Deploy with ARM templates
3. Configure monitoring

### CI/CD Pipeline

#### GitHub Actions
```yaml
name: Deploy AI Agency
on:
  push:
    branches: [main]
jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Deploy to production
        run: |
          docker-compose -f docker-compose.prod.yml up -d
```

### Monitoring in Production

#### External Monitoring
- DataDog integration
- New Relic APM
- Prometheus remote write

#### Alerting
Configure alerts in Grafana:
- High error rates
- Service downtime
- Resource exhaustion

## 📚 API Documentation

### Core Endpoints

#### Agent Orchestrator
- `GET /health` - Health check
- `GET /agents` - List agents
- `POST /tasks` - Submit task
- `GET /metrics` - Prometheus metrics

#### Technician Agent
- `GET /health` - Health check
- `POST /setup` - Setup environment
- `GET /status` - System status

#### Harvester Agent
- `GET /health` - Health check
- `POST /harvest` - Harvest URL
- `GET /knowledge` - Get knowledge base

### Authentication

All API endpoints require JWT token:
```bash
curl -H "Authorization: Bearer <token>" http://localhost:8000/agents
```

## 🎯 Best Practices

### Security
1. Rotate secrets regularly
2. Use environment variables for sensitive data
3. Enable SSL in production
4. Monitor for security events

### Performance
1. Monitor resource usage
2. Scale based on demand
3. Optimize database queries
4. Use caching effectively

### Reliability
1. Implement health checks
2. Use graceful shutdowns
3. Configure automated backups
4. Monitor error rates

### Development
1. Use feature flags
2. Implement comprehensive logging
3. Test in staging environment
4. Document changes

## 🆘 Support

### Getting Help
- Check logs: `docker-compose logs`
- Review configuration: `.env`
- Monitor health: `docker-compose ps`
- Consult documentation: `/docs`

### Emergency Procedures
1. **Service Down**: Restart with `docker-compose restart`
2. **Data Loss**: Restore from backup
3. **Security Issue**: Scale down, investigate logs
4. **Performance**: Check resources, scale if needed

---

## 🏆 Success Metrics

Monitor these KPIs:
- **Uptime**: >99.9%
- **Response Time**: <200ms (95th percentile)
- **Error Rate**: <0.1%
- **Task Success Rate**: >95%
- **Resource Utilization**: 60-80%

This deployment guide provides everything needed to successfully deploy and operate the complete AI Agency in production.
