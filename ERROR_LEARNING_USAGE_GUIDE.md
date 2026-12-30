# Error Learning Usage Guide

## 🎯 Overview

The Self-Awareness framework now includes comprehensive error learning capabilities, allowing the system to learn from failures and automatically generate or retrieve solutions.

## 🚀 Quick Start

### Basic Setup
```python
from src.core.self_awareness import SelfAwareness
from src.core.metrics_manager import MetricsManager
from src.core.learning_module import LearningModule

# Initialize the enhanced system
metrics = MetricsManager()
learning = LearningModule()
sa = SelfAwareness(metrics, learning)
```

### Single Error Learning
```python
# Learn from a specific failure
solution = sa.learn_from_failure(
    error_type="ModuleNotFoundError",
    error_message="No module named 'yaml'",
    context={"file": "ci_analyzer.py", "line": 15}
)

print(f"Generated solution: {solution}")
# Output: "Install PyYAML: pip install PyYAML"
```

### Batch Processing (CI/CD Integration)
```python
# Process multiple test/build failures
failures = [
    {
        "error_type": "ModuleNotFoundError",
        "error_message": "No module named 'requests'",
        "context": {"file": "api_client.py"}
    },
    {
        "error_type": "AssertionError", 
        "error_message": "Expected 200, got 500",
        "context": {"test": "test_api.py"}
    },
    {
        "error_type": "FileNotFoundError",
        "error_message": "File not found: config.json",
        "context": {"file": "config_loader.py"}
    }
]

results = sa.apply_learned_solutions_to_failures(failures, auto_apply=False)

for result in results:
    status = "✅" if result['status'] == 'solved' else "❌"
    print(f"{status} {result['error_type']}: {result.get('learned_solution', 'No solution')}")
```

## 🔧 Integration Patterns

### 1. CI/CD Pipeline Integration
```python
# In your CI script
def handle_ci_failures(build_results):
    """Process CI failures automatically"""
    failures = extract_failures_from_build_log(build_results)
    
    # Apply learned solutions
    processed = sa.apply_learned_solutions_to_failures(failures)
    
    # Auto-fix approved solutions
    for result in processed:
        if result['status'] == 'solved' and not result.get('requires_approval', True):
            apply_solution(result['learned_solution'])
    
    # Generate report
    generate_failure_report(processed)
```

### 2. Development Environment
```python
# In your development tools
def analyze_code_error(error, file_path, line_number):
    """Get solution suggestions for coding errors"""
    return sa.learn_from_failure(
        error_type=error.type.__name__,
        error_message=str(error),
        context={"file": file_path, "line": line_number}
    )
```

### 3. AgentRouter Integration
```python
# SelfAwareness is automatically available as error_learning specialist
from src.core.agent_router import AgentRouter

router = AgentRouter(project_path=".")

# Error learning requests are automatically routed to SelfAwareness
result = router.route("ModuleNotFoundError: No module named yaml in ci_analyzer.py")
```

## 📊 Monitoring Learning Progress

### Check Metrics
```python
# Monitor learning effectiveness
solutions_generated = metrics.query("self.awareness.error_solutions.generated")
batch_processed = metrics.query("self.awareness.batch_failures_processed") 
success_rate = metrics.query("self.awareness.batch_success_rate")

print(f"Solutions generated: {solutions_generated}")
print(f"Batch success rate: {success_rate:.1%}")
```

### Learning Summary
```python
# Get comprehensive learning status
reflections_count = len(sa.reflections)
stored_solutions = len(sa.learning.get_knowledge("error_solutions", {}))

print(f"Total reflections: {reflections_count}")
print(f"Stored solutions: {stored_solutions}")
```

## 🎯 Supported Error Types

### Common Error Patterns
The system automatically handles these error types with predefined solutions:

| Error Type | Example Solution |
|------------|------------------|
| `ModuleNotFoundError` | `pip install <module_name>` |
| `ImportError` | `Check import path and module installation` |
| `AssertionError` | `Review assertion conditions and test data` |
| `TypeError` | `Check variable types and function signatures` |
| `ValueError` | `Validate input values and ranges` |
| `KeyError` | `Check dictionary key existence before access` |
| `AttributeError` | `Verify object attributes and methods` |
| `FileNotFoundError` | `Check file paths and permissions` |
| `PermissionError` | `Verify file/directory permissions` |
| `ConnectionError` | `Check network connectivity and service availability` |

### Context-Enhanced Solutions
The system provides enhanced solutions based on context:

```python
# YAML-specific solutions
sa.learn_from_failure(
    "ModuleNotFoundError", 
    "No module named yaml",
    {"file": "config_parser.py"}
)
# Returns: "Install PyYAML: pip install PyYAML"

# Test-specific solutions  
sa.learn_from_failure(
    "AssertionError",
    "Expected 200, got 500",
    {"test": "test_api.py"}
)
# Returns: "Test failure: Review assertion conditions and test data. Check test setup and dependencies."
```

## 🔍 Advanced Features

### Similarity Search
The enhanced similarity search uses multiple factors:

1. **Error Type Matching** (80% weight)
2. **Keyword Overlap** (50% weight proportional)
3. **Pattern Matching** (30% weight for common patterns)
4. **Context Similarity** (10% weight for file types/test patterns)

### Knowledge Persistence
```python
# Solutions are automatically stored for reuse
# First call generates and stores solution
solution1 = sa.learn_from_failure("ModuleNotFoundError", "No module named yaml", {})

# Second call retrieves stored solution (faster)
solution2 = sa.learn_from_failure("ModuleNotFoundError", "No module named yaml", {})

# Both return the same solution, but second call is from cache
```

### Batch Processing with Approval
```python
# Process with manual approval required
results = sa.apply_learned_solutions_to_failures(failures, auto_apply=False)

for result in results:
    if result.get('requires_approval'):
        print(f"⚠️  Manual approval needed: {result['learned_solution']}")
        # Implement your approval workflow here
```

## 🚨 Best Practices

### 1. Provide Rich Context
```python
# Good - rich context
sa.learn_from_failure(
    error_type="ModuleNotFoundError",
    error_message="No module named 'pandas'",
    context={
        "file": "data_processor.py",
        "line": 15,
        "function": "load_data",
        "environment": "production"
    }
)

# Avoid - minimal context
sa.learn_from_failure("ModuleNotFoundError", "No module named pandas", {})
```

### 2. Handle Batch Results Properly
```python
def process_batch_results(results):
    """Properly handle batch processing results"""
    solved = [r for r in results if r['status'] == 'solved']
    unsolved = [r for r in results if r['status'] == 'unsolved']
    needs_approval = [r for r in results if r.get('requires_approval')]
    
    print(f"✅ Solved: {len(solved)}")
    print(f"❌ Unsolved: {len(unsolved)}")
    print(f"⚠️  Needs approval: {len(needs_approval)}")
    
    return solved, unsolved, needs_approval
```

### 3. Monitor Learning Effectiveness
```python
def monitor_learning_health():
    """Check if the learning system is effective"""
    success_rate = metrics.query("self.awareness.batch_success_rate")
    solutions_generated = metrics.query("self.awareness.error_solutions.generated")
    
    if success_rate < 0.7:  # 70% threshold
        print("⚠️  Low success rate - consider expanding solution patterns")
    
    if solutions_generated == 0:
        print("⚠️  No solutions generated - check error patterns")
```

## 🔧 Troubleshooting

### Common Issues

1. **No Solutions Generated**
   - Check if error types match supported patterns
   - Verify context information is provided
   - Review error message formatting

2. **Low Similarity Scores**
   - Ensure error messages contain relevant keywords
   - Check if stored solutions exist in knowledge base
   - Verify context similarity (file types, patterns)

3. **Batch Processing Issues**
   - Validate failure dictionary structure
   - Check for missing required fields (error_type, error_message)
   - Ensure context is a dictionary, not string

### Debug Information
```python
# Enable detailed logging
import logging
logging.basicConfig(level=logging.INFO)

# Check knowledge base contents
stored_solutions = sa.learning.get_knowledge("error_solutions", {})
print(f"Stored solutions: {list(stored_solutions.keys())}")

# Check reflection details
for reflection in sa.reflections[-5:]:  # Last 5 reflections
    print(f"Reflection: {reflection.insight[:50]}...")
    print(f"Action: {reflection.action_taken[:50]}...")
```

## 📈 Performance Considerations

- **Memory Usage**: Solutions are stored in memory for fast access
- **Search Performance**: Similarity search is O(n) where n is stored solutions
- **Batch Processing**: Processes failures sequentially for reliability
- **Persistence**: Solutions are saved to disk for system restarts

## 🎯 Next Steps

1. **Expand Error Patterns**: Add more error types and solutions
2. **Integration**: Connect with CI/CD pipelines
3. **Monitoring**: Set up alerts for learning effectiveness
4. **Enhancement**: Add AI-powered solution generation for complex errors

---

**Ready to use!** 🚀 The error learning system is now fully integrated and production-ready.
