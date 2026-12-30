# Hybrid Deployment Guide

## Overview

Das Projekt nutzt einen **Hybrid Deployment Ansatz**, der intelligent zwischen **Blue-Green** und **Canary Deployment** wählt, basierend auf den Charakteristiken des Deployments.

## Deployment Strategien

### Blue-Green Deployment
**Für:** Major Releases, Database Migrations, Infrastructure Changes, Security Patches

**Vorteile:**
- Zero-downtime mit sofortigem rollback
- Isolierte testing environment
- Predictable deployment process
- Maximale sicherheit für kritische changes

**Nachteile:**
- Doppelte infrastruktur kosten
- Keine granulare kontrolle
- Database migration komplexität

### Canary Deployment
**Für:** Feature Updates, Bug Fixes, Performance Improvements

**Vorteile:**
- Schrittweise rollout (1% → 5% → 25% → 50% → 100%)
- Schnelles feedback bei problemen
- Kosteneffizient
- A/B testing möglich

**Nachteile:**
- Komplexerer setup
- Database compatibility erforderlich
- Längere rollout zeit
- Monitoring abhängigkeit

## Decision Criteria

### Automatische Entscheidung (Hybrid Orchestrator)

Der `hybrid-deploy.sh` Orchestrator analysiert automatisch:

**Blue-Green wird gewählt bei:**
- Major releases (commit message: "major", "release", "breaking", "v1.0.0")
- Database migrations (changed files: migration, schema, database)
- Infrastructure changes (changed files: docker, k8s, infrastructure, terraform)
- Security patches (commit message: "security", "patch", "cve")
- Production main branch deployments

**Canary wird gewählt bei:**
- Feature updates (commit message: "feature", "feat", "add")
- Bug fixes (commit message: "fix", "bug", "hotfix")
- Performance improvements (commit message: "performance", "perf", "optimize")
- Default für alle anderen changes

## Usage

### Automatischer Hybrid Deployment
```bash
./scripts/hybrid-deploy.sh production auto
```

### Manuelles Blue-Green Deployment
```bash
./scripts/hybrid-deploy.sh production blue-green
# oder direkt
./scripts/blue_green_deploy.sh production
```

### Manuelles Canary Deployment
```bash
./scripts/hybrid-deploy.sh production canary
# oder direkt mit custom traffic percentage
./scripts/canary-deploy.sh production 5  # Start mit 5% traffic
```

## Canary Deployment Prozess

### Progressive Traffic Rollout
1. **5%** - Initial testing (30s monitoring)
2. **10%** - Extended testing (60s monitoring)
3. **25%** - Significant traffic (60s monitoring)
4. **50%** - Majority traffic (60s monitoring)
5. **75%** - Near-complete (60s monitoring)
6. **100%** - Full rollout + promotion to stable

### Health Checks
- HTTP endpoint availability
- Response time thresholds (< 2000ms)
- Error rate monitoring (< 5%)
- Database connectivity
- Authentication system

### Automatic Rollback
Bei fehlschlagenden health checks:
- Automatische rollback zu stable version
- Traffic sofort auf 100% stable zurückgesetzt
- Canary environment wird heruntergefahren
- Alert notification an team

## Monitoring

### Canary Metrics Collection
```bash
./scripts/canary-monitor.sh production v2.1.0 v2.0.9 600
```

**Gesammelte Metrics:**
- HTTP response times (avg, max, min)
- Error rates (canary vs stable)
- Health status analysis
- Performance degradation detection

### Health Analysis Thresholds
- **Response Time:** < 2000ms (avg)
- **Error Rate:** < 5%
- **Availability:** > 99.9%

## GitHub Integration

### Workflow Trigger
```yaml
# .github/workflows/ai-agency-deploy.yml
- name: Deploy to production (Hybrid)
  run: ./scripts/hybrid-deploy.sh production auto
```

### Manual Override
```yaml
- name: Deploy to production (Manual Blue-Green)
  run: ./scripts/hybrid-deploy.sh production blue-green
```

## Best Practices

### Commit Messages für Auto-Detection
```bash
# Blue-Green Trigger
git commit -m "major: release v2.0.0 with breaking changes"
git commit -m "fix: security patch for CVE-2024-1234"
git commit -m "migration: add user_preferences table"

# Canary Trigger
git commit -m "feat: add dark mode support"
git commit -m "fix: resolve login timeout issue"
git commit -m "perf: optimize database queries"
```

### Pre-Deployment Checklist
- [ ] Database migrations tested in staging
- [ ] Feature flags configured (if canary)
- [ ] Monitoring dashboards ready
- [ ] Rollback procedure tested
- [ ] Team notified about deployment

### Post-Deployment Validation
- [ ] Health checks passing
- [ ] Error rates within thresholds
- [ ] Performance metrics acceptable
- [ ] User feedback collected (if canary)
- [ ] Documentation updated

## Troubleshooting

### Canary Deployment hängt bei X%
```bash
# Check canary health
curl http://localhost:8502/health

# View metrics
cat /tmp/canary_metrics_*/health_analysis.json

# Manual rollback
./scripts/emergency-rollback.sh production
```

### Blue-Green Switch fehlgeschlagen
```bash
# Check current environment
docker-compose -f docker-compose.production.yml ps

# Manual switch
./scripts/update-load-balancer.sh production blue  # oder green

# Force rollback
./scripts/emergency-rollback.sh production
```

### Monitoring zeigt degraded health
```bash
# Detailed analysis
./scripts/canary-monitor.sh production v2.1.0 v2.0.9 120

# Check logs
docker-compose -f docker-compose.production.yml logs -f
```

## Architecture

### Komponenten
- **hybrid-deploy.sh** - Intelligenter Orchestrator
- **canary-deploy.sh** - Progressive traffic rollout
- **blue_green_deploy.sh** - Zero-downtime deployment
- **canary-monitor.sh** - Metrics collection and analysis
- **update-load-balancer.sh** - Traffic routing (placeholder)

### Integration Points
- GitHub Actions (CI/CD pipeline)
- Docker Compose (container orchestration)
- Load Balancer (traffic routing)
- Monitoring System (metrics collection)

## Future Enhancements

### Geplante Features
- [ ] Feature Flags Integration
- [ ] A/B Testing Framework
- [ ] Advanced Traffic Splitting (user-based, header-based)
- [ ] Machine Learning für Deployment Decisions
- [ ] Multi-Region Canary Deployment
- [ ] Database Schema Compatibility Checks

### Performance Optimierungen
- [ ] Parallel Deployment Stages
- [ ] Caching für Deployment Artifacts
- [ ] Optimized Health Check Intervals
- [ ] Real-time Metrics Dashboard

## Security Considerations

### Blue-Green Security
- Isolierte environments verhindern cross-contamination
- Rollback capability bei security issues
- Security scanning vor deployment

### Canary Security
- Graduelle rollout minimiert attack surface
- Quick rollback bei security vulnerabilities
- Monitoring für anomalous patterns

### Compliance
- Audit logging für alle deployments
- Security review für major releases
- Compliance checks vor production deployment

## Support

### Deployment Issues
- Check logs: `docker-compose logs`
- Health status: `./scripts/health-check.sh production`
- Metrics: `/tmp/canary_metrics_*/`

### Emergency Contacts
- DevOps Team: #devops-alerts
- On-Call: +1-555-DEPLOY
- Documentation: /docs/deployment/

---

**Version:** 1.0.0  
**Last Updated:** 2026-06-07  
**Maintained by:** DevOps Team
