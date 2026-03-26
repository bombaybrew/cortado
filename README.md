# Cortado
Agent development framework focused on workspace-centric coding tasks.

## Core Features
- Multi-agent architecture (Architect & Developer roles).
- Workspace-centric isolation: Switch between local projects with dedicated history/logs.
- Live model discovery via Together.ai.
- Precise cost and token tracking per interaction.
- Server-side folder explorer for absolute path management.

## Stack
- Backend: FastAPI (Python), SQLModel, SQLite.
- Frontend: Vanilla HTML/JS, CSS (Custom Design System).

## Usage
1. Setup Python 3.9+ & venv.
2. Install requirements (fastapi, requests, sqlmodel, uvicorn).
3. Set TOGETHER_API_KEY env var or add via Settings tab.
4. Run: uvicorn app.main:app --reload
