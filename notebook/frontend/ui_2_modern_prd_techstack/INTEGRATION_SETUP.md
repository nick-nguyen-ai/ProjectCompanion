# AI Task Management Integration Setup

This document describes the AI-powered task management feature integrated into the `/tasks` page.

## Architecture

- **Backend**: Python FastAPI + LangGraph (port 8123)
- **Frontend**: Next.js + CopilotKit React
- **Agent**: `taskAgent` - handles task creation, assignment, and status updates

## Setup Instructions

### 1. Backend Setup

Navigate to `notebook/backend/` and follow the README.md instructions:

```bash
cd notebook/backend
uv init --name aigmv-notebook-backend
uv add fastapi uvicorn copilotkit langgraph langchain langchain-openai python-dotenv pydantic
```

Create `.env` file with:
```
OPENAI_API_KEY=sk-...
PORT=8123
```

Start the backend:
```bash
uv run python main.py
```

### 2. Frontend Setup

The frontend is already configured. Ensure the backend URL is set:

Create `.env.local` in `notebook/frontend/ui_2_modern_prd_techstack/`:
```
NEXT_PUBLIC_AGENT_URL=http://localhost:8123
```

Start the frontend:
```bash
npm run dev
```

### 3. Usage

1. Navigate to `/tasks` page
2. Click the chat icon to open the AI assistant sidebar
3. Try commands like:
   - "Create a task 'Review code' assigned to Emily"
   - "Move task T010 to in-progress"
   - "Assign task T015 to Nick"

## Features

- **Conversational Task Creation**: Create tasks via natural language
- **Status Updates**: Update task status (pending/in_progress/completed)
- **Task Assignment**: Assign tasks to team members (Louis, Nick, Emily)
- **Real-time UI Updates**: Kanban board updates automatically when agent modifies tasks
- **Team Member Matching**: Uses exact names from context_ledger.json

## Technical Details

- **State Management**: Shared state via CopilotKit between frontend and backend
- **Initial Data**: Loads from `Master_Schedule.csv` and `context_ledger.json`
- **Task ID Format**: Uses "T001", "T002", etc. format
- **Status Values**: pending, in_progress, completed

