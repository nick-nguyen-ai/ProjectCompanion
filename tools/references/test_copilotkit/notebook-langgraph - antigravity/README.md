# Notebook LangGraph

A project management application powered by LangChain LangGraph and CopilotKit.

## Structure

- `agent/` - Python backend with LangGraph workflow
- `ui/` - Next.js frontend with CopilotKit integration

## Setup

### Backend

1. Navigate to `agent/` directory
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Create `.env` file with your `OPENAI_API_KEY`
4. Run the server:
   ```bash
   python -m src.server
   ```
   Server runs on port 8001 by default.

### Frontend

1. Navigate to `ui/` directory
2. Install dependencies:
   ```bash
   npm install
   ```
3. Create `.env.local` with:
   ```
   NEXT_PUBLIC_AGENT_URL=http://localhost:8001
   OPENAI_API_KEY=your_openai_api_key_here
   ```
4. Run the dev server:
   ```bash
   npm run dev
   ```
   Frontend runs on port 3002 by default.

## Features

- Task allocation from conversations
- Project management with Kanban board
- Team management
- Shared state between frontend and backend agent

