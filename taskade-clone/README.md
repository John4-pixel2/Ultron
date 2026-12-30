# Taskade Clone

AI-powered project management tool based on Taskade.

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Configure environment:
```bash
cp .env.example .env
# Edit .env with your Supabase and FreeLLM credentials
```

3. Run the server:
```bash
python main.py
```

## API Documentation

Visit http://localhost:8000/docs for interactive API documentation.

## Architecture

- **Backend:** FastAPI
- **Database:** Supabase (PostgreSQL)
- **AI:** FreeLLM
- **Real-time:** WebSockets (coming soon)

## Features

- Task management
- Project management
- Team management
- AI chat
- Performance monitoring
- MCP server

## Documentation

See [TASKADE_CLONE_SPEC.md](../TASKADE_CLONE_SPEC.md) for full specification.
