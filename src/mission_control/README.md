# Mission Control System

A comprehensive system for tracking and managing project goals, progress, and tasks.

## Features

- **Goal Management**: Define and track project goals with dependencies
- **Progress Tracking**: Monitor progress with detailed metrics
- **CLI Interface**: Easy command-line interaction
- **Decorators**: Simple integration with Python code
- **Persistence**: Automatic saving and loading of goals

## Installation

1. Install the required dependencies:
   ```bash
   pip install typer pyyaml
   ```

2. Add the mission control package to your project.

## Usage

### CLI Commands

```bash
# Show mission status
python -m src.mission_control.cli status

# List all goals
python -m src.mission_control.cli list-goals

# Add a new goal
python -m src.mission_control.cli add-goal "Test Goal" "This is a test goal" --priority high

# Update progress
python -m src.mission_control.cli update-progress test_goal 0.75

# Show goal details
python -m src.mission_control.cli show-goal test_goal
```

### Python Integration

#### Using Decorators

```python
from src.mission_control.decorators import track_progress, with_goal, goal_status

# Track progress of a function
@track_progress("data_processing", progress_step=0.1)
async def process_data():
    # Your code here
    pass

# Ensure a goal exists before execution
@with_goal("data_analysis",
          title="Data Analysis",
          description="Perform data analysis",
          priority="high")
def analyze_data():
    # Your code here
    pass

# Set goal status during execution
@goal_status("model_training", "in_progress")
def train_model():
    # Your code here
    pass
```

#### Direct API Usage

```python
from src.mission_control import get_mission_control
from src.mission_control import Goal, Priority

# Get the mission control instance
mc = get_mission_control()

# Add a new goal
goal = Goal(
    id="data_cleaning",
    title="Data Cleaning",
    description="Clean and preprocess the dataset",
    priority=Priority.HIGH
)
mc.add_goal(goal)

# Update progress
mc.update_goal_progress("data_cleaning", 0.5, {"rows_processed": 1000})

# Get next goals to work on
next_goals = mc.get_next_goals(3)
```

## Data Storage

Goals are stored in `.mission_data/goals.json` by default. This directory will be created automatically.

## Development

### Running Tests

```bash
pytest tests/
```

### Adding New Features

1. Create a new branch
2. Implement your changes
3. Add tests
4. Submit a pull request

## License

MIT
