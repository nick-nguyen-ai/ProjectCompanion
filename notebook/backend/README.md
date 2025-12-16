# AIGMV Notebook Backend

Python FastAPI backend with LangGraph for AI-powered task management.

## Setup

### Prerequisites
- Python 3.11+
- [uv](https://github.com/astral-sh/uv) package manager

### Installation

1. Navigate to backend directory:
   ```bash
   cd notebook/backend
   ```

2. Initialize project with uv:
   ```bash
   uv init --name aigmv-notebook-backend
   ```

3. Add dependencies:
   ```bash
   uv add fastapi uvicorn copilotkit langgraph langchain langchain-openai python-dotenv pydantic
   ```

4. Create `.env` file:
   ```bash
   cp .env.example .env
   ```
   Then edit `.env` and add your `OPENAI_API_KEY`.

## Running

Start the backend server:
```bash
uv run python main.py
```

Or with uvicorn directly:
```bash
uv run uvicorn src.server:app --port 8123 --reload
```

The server will run on `http://localhost:8123` by default.

## Endpoints

- `GET /health` - Health check
- `GET /` - API info
- `POST /copilotkit` - CopilotKit agent endpoint (used by frontend)

## Architecture

- **State**: `src/agent/state.py` - NotebookAgentState extends CopilotKitState
- **Tools**: `src/tools/task_tools.py` - Task management tools
- **Workflow**: `src/agent/graph.py` - LangGraph workflow (chat_node → tool_node)
- **Server**: `src/server.py` - FastAPI server with CopilotKit integration

## Initial Data

On startup, the backend loads:
- Team members from `.agent_core/context_ledger.json`
- Tasks from `data_ingest/Master_Schedule.csv`

This data is used to populate initial state when the frontend connects.

## Agent Capabilities

The `taskAgent` can:
- Create new tasks
- Update task status (pending/in_progress/completed)
- Assign tasks to team members (Louis, Nick, Emily)
- Analyze conversations to extract task assignments
- Suggest task allocations based on skills

