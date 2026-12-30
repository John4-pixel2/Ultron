# AI Agents Manual

## Overview
AI Agents Management - Comprehensive monitoring and control system for AQUAL's autonomous agents.

## Purpose
Provide real-time oversight and management of all AI agents in the system.

## Quick Start
```bash
# Example usage
streamlit run pages/ai_agents.py --server.port 8503
```

## Features
- Real-time agent status monitoring
- Performance metrics and analytics
- Agent configuration management
- Activity log tracking
- Agent control and restart capabilities

## Configuration
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| REFRESH_INTERVAL | int | 5 | Status refresh interval in seconds |
| MAX_LOG_ENTRIES | int | 10 | Maximum log entries to display |


## Usage Examples
### Example 1: Monitor Agents

**Description:** Access the AI agents dashboard

```python
# Navigate to http://localhost:8503/ai_agents
```



## Troubleshooting
### Agent shows offline

**Solution:** Check supervisor service and network connectivity

**Prevention:** Enable auto-restart in configuration



## API Reference
### /agents/status

**Method:** GET

**Description:** Get all agent statuses

**Parameters:** None



## Related Features
- [Knowledge Harvester](knowledge_harvester_manual.md)
- [Dashboard](dashboard_manual.md)

---

*This manual is automatically maintained by the Documentation Agent.*
*Last updated: 2026-02-27 18:22:19*
