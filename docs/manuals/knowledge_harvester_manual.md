# Knowledge Harvester Manual

## Overview
Knowledge Harvester - Fetches and distills insights from external sources like GitHub repos, blogs, and documentation.

## Purpose
Enable the AQUAL system to learn from the outside world and continuously expand its capabilities.

## Quick Start
```bash
# Example usage
python3 src/ai/knowledge/harvester.py
```

## Features
- URL content fetching with multiple fallback strategies
- AI-powered insight extraction and distillation
- Knowledge base integration and storage
- Research mode for topic-based discovery
- Manager AI command integration

## Configuration
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| MAX_CONTENT_SIZE | int | 10000 | Maximum content size to fetch |
| TIMEOUT | int | 30 | Request timeout in seconds |


## Usage Examples
### Example 1: Harvest from GitHub

**Description:** Fetch and analyze a GitHub repository

```python
from src.ai.knowledge.harvester import HarvesterAgent
harvester = HarvesterAgent(PROJECT_ROOT)
result = await harvester.harvest('https://git1file.com/user/repo')
```



## Troubleshooting
### Content fetch fails

**Solution:** Check URL accessibility and network connection

**Prevention:** Use raw GitHub URLs for repositories



## API Reference
### /harvest

**Method:** POST

**Description:** Harvest knowledge from URL

**Parameters:** url (required)



## Related Features
- [AI Agents](ai_agents_manual.md)
- [Knowledge Manager](knowledge_manager_manual.md)

---

*This manual is automatically maintained by the Documentation Agent.*
*Last updated: 2026-02-27 18:22:19*
