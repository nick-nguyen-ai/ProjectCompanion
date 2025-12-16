# Notebook LangGraph

A project management application powered by LangChain LangGraph and CopilotKit. This app allows users to manage tasks and project allocation through natural language conversations with an AI agent.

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
3. Create `.env` file with your `OPENAI_API_KEY`:
   ```
   OPENAI_API_KEY=your_openai_api_key_here
   ```
4. Run the server:
   ```bash
   python -m src.server
   ```
   Server runs on port 8001 by default (configurable via `LANGGRAPH_PORT` environment variable).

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
   Frontend runs on port 4000 by default.

## Features

- **Task Management**: Create, update, and assign tasks through natural language
- **Project Management**: Kanban board with task status tracking (todo, in-progress, done)
- **Team Management**: View team members and their assignments
- **Shared State**: Real-time synchronization between frontend UI and backend agent state
- **Natural Language Interface**: Chat with the AI agent to manage your project

## Usage

Once both servers are running:

1. Open the frontend at `http://localhost:4000`
2. Chat with the AI assistant in the sidebar
3. Try commands like:
   - "Create a task called 'Build login page' and assign it to Tyler"
   - "Update task 1 status to in-progress"
   - "Assign task 2 to Suhas"
   - "Create a task for building the API endpoint"

The UI will update in real-time as the agent processes your requests and updates the board.

