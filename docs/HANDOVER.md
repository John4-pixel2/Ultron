# Handover Documentation: Mission Control Dashboard

## System Overview
The Mission Control Dashboard is a real-time monitoring and management interface for tracking project goals and their progress. It's built with modern web technologies and follows best practices for maintainability and scalability.

## Key Components

### 1. Dashboard (`/templates/dashboard.html`)
- Real-time goal tracking
- Responsive design using Tailwind CSS
- Client-side auto-refresh (30s interval)
- Interactive progress visualization

### 2. API Endpoints (`/src/mission_control/web/routes.py`)
- `GET /` - Main dashboard
- `GET /api/goals` - List all goals
- `GET /api/goals/{id}` - Get specific goal
- `PUT /api/goals/{id}/progress` - Update progress

### 3. Core Configuration (`/src/mission_control/web/__init__.py`)
- Jinja2 template configuration
- Static file serving
- Custom template filters

## Development Setup

### Prerequisites
- Python 3.13+
- pip
- Node.js (for frontend assets)

### Installation
```bash
# Clone the repository
git clone <repository-url>
cd PythonProject10

# Set up virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run the development server
python -m uvicorn src.mission_control.web:app --reload
```

## Common Tasks

### Adding a New Goal
1. Use the API endpoint `POST /api/goals`
2. The dashboard will automatically update to show the new goal

### Updating Progress
1. Use `PUT /api/goals/{id}/progress` with a JSON body: `{"progress": 0.75}`
2. The progress bar will update in real-time

### Debugging
- Check server logs for errors
- Use browser developer tools for frontend issues
- API documentation available at `/docs`

## Known Issues
- None currently

## Future Enhancements
See [ROADMAP.md](../ROADMAP.md) for planned features and improvements.

## Support
For issues or questions, please contact [Your Contact Information]
