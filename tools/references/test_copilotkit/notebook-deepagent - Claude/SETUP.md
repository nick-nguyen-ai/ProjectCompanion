# Setup Guide

## Prerequisites

- Node.js 20+
- Python 3.9+
- OpenAI API Key

## Backend Setup

1. Navigate to `agent/` directory:
```bash
cd agent
```

2. Create virtual environment (recommended):
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Create `.env` file:
```bash
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY
```

5. Run the server:
```bash
# Using standalone server (recommended)
python -m src.server_standalone

# Or with uvicorn
uvicorn src.server_standalone:app --host 0.0.0.0 --port 8000
```

The server will start on `http://localhost:8000`

## Frontend Setup

1. Navigate to `ui/` directory:
```bash
cd ui
```

2. Install dependencies:
```bash
npm install
```

3. Create `.env.local` file:
```bash
NEXT_PUBLIC_AGENT_URL=http://localhost:8000
```

4. Run development server:
```bash
npm run dev
```

The frontend will start on `http://localhost:3000`

## Testing Task Allocation

1. Start both backend and frontend servers
2. Open `http://localhost:3000` in your browser
3. In the chat sidebar, paste the conversation from `conversation-task-assignment.txt`
4. Ask the agent to analyze the conversation and propose task allocations
5. The agent should extract tasks and propose allocations
6. Approve the allocations to see them appear in the Kanban board

## Troubleshooting

- **Backend not starting**: Check that port 8000 is available and OPENAI_API_KEY is set
- **Frontend can't connect**: Verify NEXT_PUBLIC_AGENT_URL matches backend URL
- **Agent not responding**: Check backend logs for errors
- **State not syncing**: Ensure agent name matches in both frontend (`notebookAgent`) and backend

