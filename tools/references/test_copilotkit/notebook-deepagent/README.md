# AIGMV Notebook - DeepAgent Version

A project management application powered by LangChain DeepAgent, similar to mastra-pm-canvas but using DeepAgent for task allocation and project management.

## Project Structure

```
notebook-deepagent/
├── agent/          # Python DeepAgent backend
└── ui/             # Next.js frontend
```

## Quick Start

### Backend (Agent)

1. Navigate to `agent/` directory
2. Install dependencies: `pip install -r requirements.txt`
3. Create `.env` file with `OPENAI_API_KEY`
4. Run server: `python -m src.server` or `uvicorn src.server:app --port 8000`

### Frontend (UI)

1. Navigate to `ui/` directory
2. Install dependencies: `npm install`
3. Create `.env.local` with `NEXT_PUBLIC_AGENT_URL=http://localhost:8000`
4. Run dev server: `npm run dev`

## Features

- Task allocation from conversations
- Project management with Kanban board
- Team member management
- Real-time state synchronization between DeepAgent and frontend
- Powered by LangChain DeepAgent with planning, filesystem, and subagent middleware

## Architecture

- **Backend**: LangChain DeepAgent (Python) with LangGraph workflow
- **Frontend**: Next.js + React + CopilotKit
- **Integration**: AG-UI protocol via LangGraphHttpAgent
- **State**: Shared state between agent and UI using CopilotKit

