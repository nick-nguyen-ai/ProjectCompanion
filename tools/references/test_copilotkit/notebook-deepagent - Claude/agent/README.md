# Notebook DeepAgent Backend

Python backend using LangChain DeepAgent for task allocation and project management.

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Create `.env` file:
```bash
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY
```

3. Run the server:
```bash
# Using standalone server (recommended)
python -m src.server_standalone
# Or
uvicorn src.server_standalone:app --host 0.0.0.0 --port 8000

# Or using main server (if copilotkit package available)
python -m src.server
# Or
uvicorn src.server:app --host 0.0.0.0 --port 8000
```

## API Endpoints

- `GET /` - Health check
- `GET /health` - Health status
- `POST /agents/notebook_agent/invoke` - Invoke agent
- `POST /agents/notebook_agent/stream` - Stream agent responses

## Architecture

- `src/agents/notebook_agent.py` - DeepAgent implementation
- `src/agents/graph.py` - LangGraph workflow
- `src/tools/` - Agent tools (task management, allocation)
- `src/state/schemas.py` - State schemas matching frontend
- `src/server.py` - FastAPI server

