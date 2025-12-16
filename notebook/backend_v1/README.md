# AIGMV Notebook Backend v1

Python FastAPI backend with LangGraph for AI-powered task management.
Based on the reference implementation from `notebook-langgraph - antigravity`.

## Setup

### Prerequisites
- Python 3.11+
- [uv](https://github.com/astral-sh/uv) package manager

### Installation

1. Navigate to backend_v1 directory:
   ```bash
   cd notebook/backend_v1
   ```

2. Install dependencies with uv:
   ```bash
   uv sync
   ```

3. Create `.env` file:
   ```bash
   cp ../backend/.env .env
   ```
   Or create new `.env` with:
   ```
   OPENAI_API_KEY=sk-your-actual-api-key-here
   PORT=8123
   ```

## Running

Start the backend server:
```bash
uv run python main.py
```

Or with uvicorn directly:
```bash
uv run uvicorn main:app --port 8123 --reload
```

The server will run on `http://localhost:8123` by default.

## Endpoints

- `GET /health` - Health check
- `GET /` - API info
- `POST /` - LangGraph agent endpoint (used by frontend via CopilotKit)

## Architecture

- **State**: `src/state/schemas.py` - NotebookAgentState extends CopilotKitState
- **Tools**: `src/tools/task_tools.py` - Task management tools
- **Workflow**: `src/agent.py` - LangGraph workflow (chat_node → tool_node)
- **Server**: `main.py` - FastAPI server with LangGraph integration

## Initial Data

On startup, the backend loads:
- Team members from `.agent_core/context_ledger.json`
- Tasks from `data_ingest/Master_Schedule.csv`

This data is used to populate initial state when the frontend connects.

## Agent Capabilities

The `taskAgent` can:
- Create new tasks with Task_ID format ("T001", "T002", etc.)
- Update task status (pending/in_progress/completed)
- Assign tasks to team members (Louis, Nick, Emily)
- Analyze conversations to extract task assignments
- Suggest task allocations based on skills

## Differences from Reference

- Task ID format: Uses "T001", "T002" instead of integer IDs
- Status values: Uses "pending", "in_progress", "completed" instead of "todo", "in-progress", "done"
- Team member assignment: Uses names ("Louis", "Nick", "Emily") instead of user IDs
- Agent name: "taskAgent" instead of "notebookAgent"
- Port: 8123 instead of 8002

