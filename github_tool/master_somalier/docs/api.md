# API Documentation

## Core Classes

### MasterSomalier

The main class for technology analysis and consulting.

```python
from master_somalier import MasterSomalier

sommelier = MasterSomalier()
```

#### Methods

##### `analyze_potentials(query: str, user_role: str) -> Dict[str, Any]`

Analyze technology potentials based on a query.

**Parameters:**
- `query` (str): The analysis query
- `user_role` (str): User role (manager, developer, executive, etc.)

**Returns:**
- `Dict[str, Any]`: Analysis results with recommendations and roadmaps

**Example:**
```python
result = await sommelier.analyze_potentials(
    "What are our biggest technology potentials?",
    "manager"
)
```

##### `get_technology_inventory() -> Dict[str, Any]`

Get the current technology inventory.

**Returns:**
- `Dict[str, Any]`: Technology inventory with categories and details

##### `add_integration(integration: Integration)`

Add a framework integration.

**Parameters:**
- `integration`: Integration instance (CrewAI, Streamlit, etc.)

## Integrations

### CrewAI Integration

```python
from master_somalier.integrations import CrewAIIntegration

crewai = CrewAIIntegration(sommelier)
result = await crewai.run_analysis("Analyze our AI stack", "ai_analysis")
```

### Streamlit Dashboard

```python
from master_somalier.dashboard import run_dashboard

run_dashboard()  # Opens dashboard on localhost:8501
```

## Configuration

### Environment Variables

- `OPENAI_API_KEY`: OpenAI API key
- `ANTHROPIC_API_KEY`: Anthropic API key
- `CREWAI_ENABLED`: Enable CrewAI integration
- `MONITORING_ENABLED`: Enable performance monitoring

### Configuration File

Create `config/sommelier.yaml`:

```yaml
analysis:
  depth: comprehensive
  focus_areas: [ai_ml, backend, frontend]

integrations:
  crewai:
    enabled: true
    agents: 6

monitoring:
  enabled: true
  metrics: [response_time, accuracy]
```

## Error Handling

The Master Somalier includes comprehensive error handling:

```python
try:
    result = await sommelier.analyze_potentials(query, role)
    if result["success"]:
        # Process successful result
        pass
    else:
        # Handle analysis error
        print(f"Error: {result['error']}")
except Exception as e:
    # Handle unexpected errors
    print(f"Unexpected error: {e}")
```
