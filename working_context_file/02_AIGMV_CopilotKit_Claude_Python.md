# AIGMV Notebook - Python Backend Architecture Plan

## Overview

This plan designs a **Python FastAPI backend** with LangGraph to manage all 10 features of the AIGMV Notebook validation platform. The system uses **LangGraph (Python)** for agent orchestration and **AG-UI protocol** for agent-to-UI communication via **CopilotKit 1.50**.

**Architecture:** Python FastAPI backend + Next.js React frontend

**Key Goals:**
- Streamline report/slide generation using context files
- Provide central knowledge hub for project onboarding
- Integrate AI into current validation workflow
- Enable real-time visualization of agent execution
- **Offload user-provided context** (conversations, emails) to project folders

**Test Case:** ChatEval multi-agent LLM evaluation system validation (Medium risk)

---

## 1. System Architecture

```
┌───────────────────── Frontend (Next.js) ─────────────────────┐
│  Location: /notebook/frontend/ui_2_modern_prd_techstack/     │
│  UI Pages + CopilotKit Provider                              │
│  - useCoAgent() for agent state                              │
│  - useRenderToolCall() for tool visualization                │
│  - useCoAgentStateRender() for state rendering               │
└──────────────────────┬───────────────────────────────────────┘
                       │ AG-UI Protocol (HTTP/WebSocket)
┌──────────────────────┴───────────────────────────────────────┐
│  Backend: FastAPI + Python (Port 8123)                       │
│  Location: /notebook/backend/                                │
│                                                               │
│  DeepAgent + LangGraph orchestrator                          │
│  State: CopilotKitState subclass with:                       │
│    { currentFeature, toolExecutions, dashboardState,         │
│      knowledgeState, reportState, executionTrace }           │
│                                                               │
│  Tools (Python functions):                                   │
│  - generate_report(type, options)                            │
│  - search_knowledge(query)                                   │
│  - offload_context(content, destination)   ← NEW!            │
│  - sync_project_status()                                     │
│  - update_dashboard()                                        │
│                                                               │
│  Integration:                                                │
│  - copilotkit_emit_state() for streaming state updates       │
│  - copilotkit_emit_message() for progress messages           │
│  - add_langgraph_fastapi_endpoint() for AG-UI setup          │
└──────────────────────┬───────────────────────────────────────┘
                       │ Reads/Writes via Python pathlib
┌──────────────────────┴───────────────────────────────────────┐
│  Shared Project Folders (accessed from parent dirs)          │
│                                                               │
│  ../../.agent_core/                                          │
│    ├── context_ledger.json   ← Single source of truth        │
│    ├── scripts/file_ops.py   ← Atomic JSON operations        │
│    └── config.yaml            ← LLM/memory config            │
│                                                               │
│  ../../knowledge/                                             │
│    ├── project/              ← Project docs                  │
│    └── reports/              ← Generated reports             │
│                                                               │
│  ../../data_ingest/                                           │
│    ├── Master_Schedule.csv   ← Task tracking                 │
│    └── Issue_Log.csv         ← Issue tracking                │
│                                                               │
│  ../../team_logs/                                             │
│    ├── agent/activity.log    ← Agent actions                 │
│    └── offloaded_context/    ← Saved conversations/emails    │
└───────────────────────────────────────────────────────────────┘
```

**Data Flow:**
```
User Query (Frontend) → HTTP POST /copilotkit → FastAPI Backend
  → Agent processes in StateGraph → State updates
  → copilotkit_emit_state() → Frontend receives update via AG-UI
  → Tool execution → Tool reads/writes shared folders (pathlib)
  → Result → Update context ledger → Persist

Context Offloading (NEW):
User: "Save this conversation for later reference"
  → Agent calls offload_context(content, "team_logs/conversations/")
  → File written to ../../team_logs/conversations/conv_YYYYMMDD_HHMMSS.md
  → Confirmation shown in UI via copilotkit_emit_message()
```

**Communication Protocol:**
- Frontend → Backend: HTTP POST to `/copilotkit` endpoint
- Backend → Frontend: AG-UI events via CopilotKit SDK
- State streaming: `copilotkit_emit_state()` function
- Message streaming: `copilotkit_emit_message()` for long-running tasks

---

## 2. Python Backend Setup

### Directory Structure

```
D:\AI projects\Testing\ProjectCompanion\
│
├── notebook/
│   ├── backend/                              # NEW - Python backend
│   │   ├── main.py                          # FastAPI entry point
│   │   ├── .env                             # Environment config
│   │   ├── pyproject.toml                   # Dependencies
│   │   │
│   │   └── src/
│   │       ├── agent/                       # Agent layer
│   │       │   ├── __init__.py
│   │       │   ├── aigmv_agent.py          # Main StateGraph
│   │       │   ├── state.py                 # State schema
│   │       │   └── nodes/                   # Feature nodes
│   │       │       ├── report_studio.py
│   │       │       ├── knowledge_hub.py
│   │       │       ├── project_cockpit.py
│   │       │       └── agent_graph.py
│   │       │
│   │       ├── tools/                       # Agent tools
│   │       │   ├── __init__.py
│   │       │   ├── report_generator.py
│   │       │   ├── knowledge_search.py
│   │       │   ├── context_offload.py      # NEW
│   │       │   ├── project_sync.py
│   │       │   └── dashboard_updater.py
│   │       │
│   │       └── utils/                       # Utilities
│   │           ├── __init__.py
│   │           ├── path_resolver.py        # Shared folder access
│   │           ├── context_ledger.py       # Ledger operations
│   │           ├── csv_parser.py           # CSV parsing
│   │           └── report_templates.py     # Report generation
│   │
│   └── frontend/                            # Existing (keep)
│       └── ui_2_modern_prd_techstack/
│
├── .agent_core/                             # Existing (shared)
│   ├── context_ledger.json
│   ├── scripts/file_ops.py                  # Reuse for atomic ops
│   └── config.yaml
│
└── tools/plugins/aigmv_dcr/                 # Existing (reuse)
    ├── analyzer.py                          # DCR analysis
    └── framework_detector.py
```

### Dependencies (pyproject.toml)

```toml
[project]
name = "aigmv-notebook-backend"
version = "0.1.0"
requires-python = ">=3.11"

dependencies = [
    "fastapi>=0.115.12",
    "uvicorn>=0.38.0",
    "python-dotenv>=1.0.0",

    # CopilotKit & LangGraph
    "copilotkit>=0.1.70",
    "ag-ui-langgraph>=0.0.18",
    "langgraph>=1.0.1",
    "langchain>=1.0.1",
    "langchain-openai>=1.0.1",
    "langchain-anthropic>=0.3.0",

    # LLM SDKs
    "openai>=1.109.1",
    "anthropic>=0.50.0",

    # Data processing
    "pydantic>=2.0.0,<3.0.0",
    "pyyaml>=6.0",

    # File operations
    "aiofiles>=24.1.0",
]

[tool.uv]
dev-dependencies = [
    "pytest>=8.0.0",
    "pytest-asyncio>=0.24.0",
]
```

### FastAPI Main Entry Point

**File:** `notebook/backend/main.py`

```python
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import uvicorn

from ag_ui_langgraph import add_langgraph_fastapi_endpoint
from src.agent.aigmv_agent import create_aigmv_graph

# Load environment variables
load_dotenv()

# Create FastAPI app
app = FastAPI(
    title="AIGMV Notebook Backend",
    description="Python LangGraph backend for AIGMV validation platform",
    version="0.1.0"
)

# CORS middleware for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Frontend at localhost:3000
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create LangGraph agent
agent_graph = create_aigmv_graph()

# Add CopilotKit endpoint (AG-UI protocol)
add_langgraph_fastapi_endpoint(
    app=app,
    agent=agent_graph,
    agent_name="aigmv_agent",
    path="/copilotkit"
)

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "agent": "aigmv_agent"}

if __name__ == "__main__":
    port = int(os.getenv("PORT", 8123))
    uvicorn.run(
        "main:app",
        host="127.0.0.1",
        port=port,
        reload=True,
        log_level="info"
    )
```

### Environment Configuration

**File:** `notebook/backend/.env`

```env
# LLM Provider
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...

# Backend Config
PORT=8123
LOG_LEVEL=info

# Project Paths (relative to backend/)
PROJECT_ROOT=../../
CONTEXT_LEDGER_PATH=../../.agent_core/context_ledger.json
KNOWLEDGE_PATH=../../knowledge/
DATA_INGEST_PATH=../../data_ingest/
TEAM_LOGS_PATH=../../team_logs/
```

---

## 3. Agent State Schema

**File:** `notebook/backend/src/agent/state.py`

```python
from typing import Literal, Optional, List, Dict, Any
from dataclasses import dataclass, field
from datetime import datetime
from copilotkit import CopilotKitState
from langchain_core.messages import BaseMessage

@dataclass
class Task:
    """Represents a task in the agent's workflow"""
    id: str
    name: str
    status: Literal["pending", "running", "completed", "failed"]
    created_at: datetime = field(default_factory=datetime.now)

@dataclass
class ToolExecution:
    """Represents a tool execution event"""
    tool_name: str
    status: Literal["started", "running", "success", "error"]
    args: Dict[str, Any]
    result: Optional[Any] = None
    error: Optional[str] = None
    timestamp: datetime = field(default_factory=datetime.now)

@dataclass
class DashboardState:
    """State for project cockpit dashboard"""
    project_health: Literal["healthy", "at-risk", "critical"]
    completion_rate: float
    pass_rate: float
    open_issues: int
    days_remaining: int
    recent_activity: List[Dict[str, Any]] = field(default_factory=list)
    risk_alerts: List[str] = field(default_factory=list)

@dataclass
class KnowledgeState:
    """State for knowledge hub"""
    search_results: List[Dict[str, Any]] = field(default_factory=list)
    current_query: Optional[str] = None
    cited_sources: List[str] = field(default_factory=list)

@dataclass
class ReportState:
    """State for report generation"""
    generation_stage: Optional[str] = None
    report_type: Optional[str] = None
    progress: int = 0
    cited_sources: List[str] = field(default_factory=list)

@dataclass
class ExecutionNode:
    """Represents a node in the execution trace"""
    node_name: str
    status: Literal["active", "completed", "error"]
    timestamp: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)

class AIGMVState(CopilotKitState):
    """
    Main agent state that inherits from CopilotKitState.

    This enables automatic state streaming to the frontend via AG-UI protocol.
    """

    # Feature routing
    current_feature: Optional[str] = None
    current_task: Optional[Task] = None

    # Execution tracking
    tool_executions: List[ToolExecution] = field(default_factory=list)
    execution_trace: List[ExecutionNode] = field(default_factory=list)

    # Project context
    project_context: Optional[Dict[str, Any]] = None

    # Feature-specific states
    dashboard_state: DashboardState = field(default_factory=lambda: DashboardState(
        project_health="healthy",
        completion_rate=0.0,
        pass_rate=0.0,
        open_issues=0,
        days_remaining=0
    ))
    knowledge_state: KnowledgeState = field(default_factory=KnowledgeState)
    report_state: ReportState = field(default_factory=ReportState)

    # Error tracking
    errors: List[Dict[str, Any]] = field(default_factory=list)

def create_initial_state() -> AIGMVState:
    """Factory function to create initial agent state"""
    return AIGMVState(
        current_feature=None,
        current_task=None,
        tool_executions=[],
        execution_trace=[],
        project_context=None,
        dashboard_state=DashboardState(
            project_health="healthy",
            completion_rate=0.0,
            pass_rate=0.0,
            open_issues=0,
            days_remaining=0
        ),
        knowledge_state=KnowledgeState(),
        report_state=ReportState(),
        errors=[]
    )
```

---

## 4. LangGraph Agent Orchestrator

**File:** `notebook/backend/src/agent/aigmv_agent.py`

```python
from typing import Literal
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from langchain_core.runnables import RunnableConfig
from langchain_anthropic import ChatAnthropic

from .state import AIGMVState, ExecutionNode
from .nodes.report_studio import execute_report_studio
from .nodes.knowledge_hub import execute_knowledge_hub
from .nodes.project_cockpit import execute_project_cockpit
from .nodes.agent_graph import execute_agent_graph
from copilotkit import copilotkit_emit_state, copilotkit_emit_message

# Initialize LLM
llm = ChatAnthropic(model="claude-sonnet-4-5", temperature=0)

async def understand_intent(
    state: AIGMVState,
    config: RunnableConfig
) -> AIGMVState:
    """
    Analyze user message to understand intent and route to appropriate feature.
    """
    messages = state.get("messages", [])
    if not messages:
        return state

    last_message = messages[-1].content

    # Emit progress message
    await copilotkit_emit_message(
        config,
        "Understanding your request..."
    )

    # Use LLM to classify intent
    classification_prompt = f"""
    Analyze this user request and classify it into one of these features:
    - report: Report generation (MVR, slides, DCR)
    - knowledge: Knowledge search or document summarization
    - dashboard: Project status, health metrics, cockpit view
    - graph: Agent execution visualization
    - sync: Sync from Master_Schedule.csv or Issue_Log.csv
    - offload: Save conversation or email to project folders

    User request: {last_message}

    Return only the feature name.
    """

    response = await llm.ainvoke([{"role": "user", "content": classification_prompt}])
    feature = response.content.strip().lower()

    # Update state
    state["current_feature"] = feature
    state["execution_trace"].append(ExecutionNode(
        node_name="understand_intent",
        status="completed",
        metadata={"detected_feature": feature}
    ))

    # Emit state update to frontend
    await copilotkit_emit_state(config, state)

    return state

def route_to_feature(state: AIGMVState) -> Literal[
    "report_studio",
    "knowledge_hub",
    "project_cockpit",
    "agent_graph",
    "sync_status",
    "context_offload",
    END
]:
    """Route to the appropriate feature node based on intent"""
    feature = state.get("current_feature")

    routing_map = {
        "report": "report_studio",
        "knowledge": "knowledge_hub",
        "dashboard": "project_cockpit",
        "graph": "agent_graph",
        "sync": "sync_status",
        "offload": "context_offload"
    }

    return routing_map.get(feature, END)

def create_aigmv_graph() -> StateGraph:
    """
    Create the main AIGMV agent graph with all features.
    """

    # Create state graph
    graph = StateGraph(AIGMVState)

    # Add nodes
    graph.add_node("understand_intent", understand_intent)
    graph.add_node("report_studio", execute_report_studio)
    graph.add_node("knowledge_hub", execute_knowledge_hub)
    graph.add_node("project_cockpit", execute_project_cockpit)
    graph.add_node("agent_graph", execute_agent_graph)

    # Set entry point
    graph.set_entry_point("understand_intent")

    # Add conditional routing
    graph.add_conditional_edges(
        "understand_intent",
        route_to_feature,
        {
            "report_studio": "report_studio",
            "knowledge_hub": "knowledge_hub",
            "project_cockpit": "project_cockpit",
            "agent_graph": "agent_graph",
            END: END
        }
    )

    # Feature nodes return to END
    graph.add_edge("report_studio", END)
    graph.add_edge("knowledge_hub", END)
    graph.add_edge("project_cockpit", END)
    graph.add_edge("agent_graph", END)

    # Compile with memory checkpointing
    memory = MemorySaver()
    compiled_graph = graph.compile(checkpointer=memory)

    return compiled_graph
```

---

## 5. Tool Implementation Examples

### Tool 1: Report Generator (Python)

**File:** `notebook/backend/src/tools/report_generator.py`

```python
from typing import Literal, Optional
from datetime import datetime
from langchain_core.runnables import RunnableConfig
from copilotkit import copilotkit_emit_message

from ..utils.context_ledger import read_context_ledger
from ..utils.path_resolver import write_project_file
from ..utils.report_templates import generate_mvr_markdown, generate_slides_markdown

async def generate_report(
    report_type: Literal["mvr", "slides", "dcr"],
    author: Optional[str] = None,
    include_detailed: bool = True,
    config: Optional[RunnableConfig] = None
) -> dict:
    """
    Generate validation reports (MVR, slides, DCR).

    This function reads the context ledger and generates formatted reports.
    All report generation is done in Python (no CLI delegation).
    """

    # Emit progress message
    if config:
        await copilotkit_emit_message(
            config,
            f"Generating {report_type.upper()} report..."
        )

    try:
        # Read context ledger (Python dict)
        ledger = await read_context_ledger()

        # Generate report content based on type
        if report_type == "mvr":
            report_content = generate_mvr_markdown(
                ledger=ledger,
                author=author or "AIGMV Agent",
                include_detailed=include_detailed
            )
            file_name = f"mvr_{ledger['project_metadata']['name']}_{int(datetime.now().timestamp())}.md"

        elif report_type == "slides":
            report_content = generate_slides_markdown(ledger)
            file_name = f"slides_{ledger['project_metadata']['name']}_{int(datetime.now().timestamp())}.md"

        else:  # dcr
            # Import DCR analyzer from existing plugin
            from tools.plugins.aigmv_dcr.analyzer import analyze_codebase

            codebase_path = ledger['project_metadata'].get('codebase_path', 'dev_code/')
            dcr_results = analyze_codebase(codebase_path)

            report_content = format_dcr_report(dcr_results)
            file_name = f"dcr_{ledger['project_metadata']['name']}_{int(datetime.now().timestamp())}.json"

        # Write to knowledge/reports/
        file_path = f"knowledge/reports/{file_name}"
        await write_project_file(file_path, report_content)

        # Emit success message
        if config:
            await copilotkit_emit_message(
                config,
                f"✓ Report generated: {file_path}"
            )

        return {
            "success": True,
            "file_path": file_path,
            "report_type": report_type
        }

    except Exception as e:
        error_msg = f"Failed to generate report: {str(e)}"

        if config:
            await copilotkit_emit_message(config, f"✗ {error_msg}")

        return {
            "success": False,
            "error": error_msg
        }

def format_dcr_report(dcr_results: dict) -> str:
    """Format DCR analysis results as JSON report"""
    import json
    return json.dumps(dcr_results, indent=2)
```

### Tool 2: Context Offload (NEW - Python)

**File:** `notebook/backend/src/tools/context_offload.py`

```python
from typing import Literal, Optional
from datetime import datetime
from langchain_core.runnables import RunnableConfig
from copilotkit import copilotkit_emit_message

from ..utils.path_resolver import write_project_file

async def offload_context(
    content: str,
    title: Optional[str] = None,
    category: Literal["conversation", "email", "meeting_notes", "reference", "other"] = "other",
    config: Optional[RunnableConfig] = None
) -> dict:
    """
    Save user-provided context (conversations, emails, notes) to project folders.

    This enables users to export important discussions and reference material
    to the project for future use.
    """

    # Emit progress message
    if config:
        await copilotkit_emit_message(
            config,
            f"Saving {category} to project records..."
        )

    try:
        # Generate filename with timestamp
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        sanitized_title = (title or "context").lower()
        sanitized_title = "".join(c if c.isalnum() or c == " " else "_" for c in sanitized_title)
        sanitized_title = "_".join(sanitized_title.split())[:50]

        file_name = f"{category}_{sanitized_title}_{timestamp}.md"
        file_path = f"team_logs/offloaded_context/{file_name}"

        # Format content with metadata
        formatted_content = f"""# {title or 'Offloaded Context'}

**Category:** {category}
**Saved:** {datetime.now().isoformat()}
**Source:** User request via AIGMV Notebook

---

{content}
"""

        # Write to team_logs/offloaded_context/
        await write_project_file(file_path, formatted_content)

        # Emit success message
        if config:
            await copilotkit_emit_message(
                config,
                f"✓ Context saved to {file_path}"
            )

        return {
            "success": True,
            "file_path": file_path,
            "message": f"Context saved to {file_path}"
        }

    except Exception as e:
        error_msg = f"Failed to save context: {str(e)}"

        if config:
            await copilotkit_emit_message(config, f"✗ {error_msg}")

        return {
            "success": False,
            "error": error_msg
        }
```

### Tool 3: Knowledge Search (Python)

**File:** `notebook/backend/src/tools/knowledge_search.py`

```python
from pathlib import Path
from typing import List, Dict, Any, Optional
import re
from langchain_core.runnables import RunnableConfig
from copilotkit import copilotkit_emit_message

from ..utils.path_resolver import PROJECT_ROOT

async def search_knowledge(
    query: str,
    limit: int = 10,
    config: Optional[RunnableConfig] = None
) -> dict:
    """
    Search across knowledge base (context files, reports, logs).

    Uses full-text search with relevance ranking.
    """

    # Emit progress message
    if config:
        await copilotkit_emit_message(
            config,
            f"Searching knowledge base for: {query}"
        )

    try:
        # Define search paths
        search_dirs = [
            PROJECT_ROOT / "knowledge",
            PROJECT_ROOT / "data_ingest",
            PROJECT_ROOT / "team_logs",
            PROJECT_ROOT / ".agent_core"
        ]

        results = []

        # Search files
        for search_dir in search_dirs:
            if not search_dir.exists():
                continue

            for file_path in search_dir.rglob("*"):
                if not file_path.is_file():
                    continue

                # Skip binary files
                if file_path.suffix in [".pyc", ".log", ".db"]:
                    continue

                try:
                    content = file_path.read_text(encoding="utf-8")

                    # Simple relevance scoring (count query term occurrences)
                    score = content.lower().count(query.lower())

                    if score > 0:
                        # Extract snippet with context
                        snippet = extract_snippet(content, query)

                        results.append({
                            "file_path": str(file_path.relative_to(PROJECT_ROOT)),
                            "score": score,
                            "snippet": snippet,
                            "file_type": file_path.suffix
                        })

                except Exception:
                    continue  # Skip files that can't be read

        # Sort by relevance score
        results.sort(key=lambda x: x["score"], reverse=True)
        results = results[:limit]

        # Emit success message
        if config:
            await copilotkit_emit_message(
                config,
                f"✓ Found {len(results)} results"
            )

        return {
            "success": True,
            "results": results,
            "query": query,
            "total": len(results)
        }

    except Exception as e:
        error_msg = f"Search failed: {str(e)}"

        if config:
            await copilotkit_emit_message(config, f"✗ {error_msg}")

        return {
            "success": False,
            "error": error_msg,
            "results": []
        }

def extract_snippet(content: str, query: str, context_chars: int = 200) -> str:
    """Extract a snippet around the query term with context"""
    query_lower = query.lower()
    content_lower = content.lower()

    index = content_lower.find(query_lower)
    if index == -1:
        return content[:context_chars] + "..."

    start = max(0, index - context_chars // 2)
    end = min(len(content), index + len(query) + context_chars // 2)

    snippet = content[start:end]
    if start > 0:
        snippet = "..." + snippet
    if end < len(content):
        snippet = snippet + "..."

    return snippet
```

---

## 6. Utility Modules

### Path Resolver (Shared Folder Access)

**File:** `notebook/backend/src/utils/path_resolver.py`

```python
from pathlib import Path
from typing import Union
import os

# Project root is 2 levels up from backend folder
# /notebook/backend/ → /ProjectCompanion/
BACKEND_DIR = Path(__file__).parent.parent.parent  # src/utils/ → backend/
PROJECT_ROOT = BACKEND_DIR.parent.parent  # backend/ → notebook/ → ProjectCompanion/

# Define paths to shared folders
PATHS = {
    "context_ledger": PROJECT_ROOT / ".agent_core" / "context_ledger.json",
    "config": PROJECT_ROOT / ".agent_core" / "config.yaml",
    "knowledge": PROJECT_ROOT / "knowledge",
    "reports": PROJECT_ROOT / "knowledge" / "reports",
    "project_docs": PROJECT_ROOT / "knowledge" / "project",
    "data_ingest": PROJECT_ROOT / "data_ingest",
    "team_logs": PROJECT_ROOT / "team_logs",
    "agent_logs": PROJECT_ROOT / "team_logs" / "agent",
    "offloaded_context": PROJECT_ROOT / "team_logs" / "offloaded_context",
}

def validate_path(file_path: Path) -> None:
    """
    Security check: ensure path is within project root.

    Raises:
        ValueError: If path is outside project root
    """
    resolved = file_path.resolve()
    if not str(resolved).startswith(str(PROJECT_ROOT)):
        raise ValueError(f"Access denied: Path outside project root")

async def read_project_file(relative_path: Union[str, Path]) -> str:
    """
    Read file with security check.

    Args:
        relative_path: Path relative to PROJECT_ROOT

    Returns:
        File contents as string
    """
    full_path = PROJECT_ROOT / relative_path
    validate_path(full_path)

    import aiofiles
    async with aiofiles.open(full_path, "r", encoding="utf-8") as f:
        return await f.read()

async def write_project_file(
    relative_path: Union[str, Path],
    content: str
) -> None:
    """
    Write file with security check and atomic write.

    Args:
        relative_path: Path relative to PROJECT_ROOT
        content: Content to write
    """
    full_path = PROJECT_ROOT / relative_path
    validate_path(full_path)

    # Ensure directory exists
    full_path.parent.mkdir(parents=True, exist_ok=True)

    # Atomic write (write to temp, then rename)
    import aiofiles
    temp_path = full_path.with_suffix(".tmp")

    async with aiofiles.open(temp_path, "w", encoding="utf-8") as f:
        await f.write(content)

    # Rename (atomic on most filesystems)
    temp_path.replace(full_path)
```

### Context Ledger Operations

**File:** `notebook/backend/src/utils/context_ledger.py`

```python
import json
from typing import Dict, Any, Callable
from pathlib import Path
import aiofiles

from .path_resolver import PATHS

async def read_context_ledger() -> Dict[str, Any]:
    """
    Read context ledger JSON file.

    Returns:
        Context ledger as dictionary
    """
    ledger_path = PATHS["context_ledger"]

    async with aiofiles.open(ledger_path, "r", encoding="utf-8") as f:
        content = await f.read()
        return json.loads(content)

async def update_context_ledger(
    update_fn: Callable[[Dict[str, Any]], Dict[str, Any]]
) -> Dict[str, Any]:
    """
    Update context ledger atomically.

    Args:
        update_fn: Function that takes current ledger and returns updated ledger

    Returns:
        Updated context ledger
    """
    # Use existing atomic write from .agent_core/scripts/file_ops.py
    # Import the existing utility
    import sys
    sys.path.append(str(PATHS["context_ledger"].parent.parent / "scripts"))

    from file_ops import atomic_write_json

    # Read current ledger
    ledger = await read_context_ledger()

    # Apply update function
    updated_ledger = update_fn(ledger)

    # Write atomically with backup
    ledger_path = PATHS["context_ledger"]
    atomic_write_json(str(ledger_path), updated_ledger)

    return updated_ledger

async def get_project_metadata() -> Dict[str, Any]:
    """Get project metadata from context ledger"""
    ledger = await read_context_ledger()
    return ledger.get("project_metadata", {})

async def get_validation_plan() -> Dict[str, Any]:
    """Get validation plan from context ledger"""
    ledger = await read_context_ledger()
    return ledger.get("validation_plan", {})

async def get_team_members() -> list:
    """Get team members from context ledger"""
    ledger = await read_context_ledger()
    return ledger.get("team_members", [])
```

**All Operations in Python:**
- Read/write context ledger (async JSON operations)
- Generate reports (Python template functions)
- Parse CSV files (Python csv module or pandas)
- Search knowledge base (pathlib + full-text search)
- Offload user context (async file operations)

---

## 7. Frontend Integration (Next.js)

The frontend integration remains the same as the TypeScript version, using CopilotKit React hooks:

**File:** `notebook/frontend/ui_2_modern_prd_techstack/app/layout.tsx`

```typescript
import { CopilotKit } from "@copilotkit/react-core";

export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <body>
        <CopilotKit
          runtimeUrl="http://localhost:8123/copilotkit"
          agent="aigmv_agent"
        >
          {children}
        </CopilotKit>
      </body>
    </html>
  );
}
```

**Custom Hook:** `app/hooks/useAIGMVAgent.ts`
**Tool Renderers:** `app/components/agent/ToolCallRenderer.tsx`

Frontend implementation is identical to TypeScript version - React hooks connect to Python backend via HTTP.

---

## 8. Implementation Phases

### Phase 1: Backend Setup (2-3 days)

**Tasks:**
1. Create `notebook/backend/` directory structure
2. Install dependencies: `uv add copilotkit langgraph langchain-anthropic fastapi uvicorn`
3. Create `main.py` with FastAPI setup
4. Create `.env` with API keys
5. Test: Run backend on port 8123, check `/health` endpoint

**Verification:**
```bash
cd notebook/backend
uv run python main.py
# Open browser: http://localhost:8123/health
# Should see: {"status": "healthy", "agent": "aigmv_agent"}
```

### Phase 2: State & Agent Core (2-3 days)

**Tasks:**
1. Implement `src/agent/state.py` with `AIGMVState` class
2. Implement `src/agent/aigmv_agent.py` with basic StateGraph
3. Implement `understand_intent` and `route_to_feature` nodes
4. Test: Send request to `/copilotkit`, verify routing

**Verification:**
```python
# Test with curl or Postman
POST http://localhost:8123/copilotkit
{
  "messages": [{"role": "user", "content": "Generate MVR report"}]
}
# Should route to report_studio node
```

### Phase 3: Shared Folder Access (2 days)

**Tasks:**
1. Implement `src/utils/path_resolver.py` with security validation
2. Implement `src/utils/context_ledger.py` reusing `.agent_core/scripts/file_ops.py`
3. Test: Read context_ledger.json from backend
4. Test: Write test file to `team_logs/`

**Verification:**
```python
# Test read
from src.utils.context_ledger import read_context_ledger
ledger = await read_context_ledger()
print(ledger["project_metadata"])

# Test write
from src.utils.path_resolver import write_project_file
await write_project_file("team_logs/test.txt", "Hello from Python backend")
```

### Phase 4: Report Studio + Context Offload (3-4 days)

**Tasks:**
1. Implement `src/tools/report_generator.py`
2. Implement `src/tools/context_offload.py` (NEW)
3. Implement `src/utils/report_templates.py`
4. Implement `src/agent/nodes/report_studio.py`
5. Test with ChatEval data: Generate MVR, offload conversation

**Verification:**
```python
# Test MVR generation
POST http://localhost:8123/copilotkit
{"messages": [{"role": "user", "content": "Generate MVR for ChatEval"}]}
# Check: knowledge/reports/mvr_ChatEval_*.md created

# Test context offload
POST http://localhost:8123/copilotkit
{"messages": [{"role": "user", "content": "Save this conversation about LangChain issues: <conversation text>"}]}
# Check: team_logs/offloaded_context/conversation_*.md created
```

### Phase 5: Knowledge Hub + Cockpit (2-3 days)

**Tasks:**
1. Implement `src/tools/knowledge_search.py`
2. Implement `src/agent/nodes/knowledge_hub.py`
3. Implement `src/agent/nodes/project_cockpit.py`
4. Test: Search ChatEval docs, update dashboard

### Phase 6: Frontend Integration (2-3 days)

**Tasks:**
1. Update `app/layout.tsx` with CopilotKit provider pointing to backend
2. Create `app/hooks/useAIGMVAgent.ts`
3. Implement `app/components/agent/ToolCallRenderer.tsx`
4. Test: Send message from frontend, verify tool renderers appear

**Verification:**
- Open frontend: http://localhost:3000
- Type: "Generate MVR report"
- Should see ReportCard component with progress, then success

### Phase 7: Testing & Polish (2-3 days)

**Tasks:**
1. Integration testing with ChatEval data
2. Error handling improvements
3. Performance optimization
4. Documentation

---

## 9. Key Design Decisions

### 1. Python Backend vs TypeScript Backend

**Chosen:** Python FastAPI backend

**Rationale:**
- Existing Python infrastructure (DCR plugin, context ledger utilities)
- Python LangGraph has same capabilities as LangGraph.js
- Team familiarity with Python for data/ML work
- Reference implementations already exist in `tools/references/`

**Trade-off:**
- Requires running separate backend process (port 8123)
- More complex deployment than Next.js API routes
- But: Better separation of concerns, easier to scale

### 2. CopilotKitState vs Custom State

**Chosen:** Inherit from `CopilotKitState`

**Rationale:**
- Automatic state streaming to frontend via AG-UI
- No manual serialization needed
- Built-in support for messages, actions, frontend tools

**Trade-off:**
- Must use CopilotKit's state conventions
- But: Saves significant boilerplate code

### 3. Shared Folder Access Pattern

**Chosen:** Relative path resolution from `notebook/backend/` to parent directories

**Rationale:**
- Both CLI and Notebook agents access same data
- Single source of truth (context_ledger.json)
- No data duplication or sync issues

**Security:**
- Path validation prevents directory traversal attacks
- All paths must be within PROJECT_ROOT

### 4. Reusing Existing Python Infrastructure

**Chosen:** Import and reuse existing utilities

**Rationale:**
- `.agent_core/scripts/file_ops.py` - atomic JSON writes (already tested)
- `tools/plugins/aigmv_dcr/` - DCR analysis (production-ready)
- `.agent_core/config.yaml` - configuration system

**Pattern:**
```python
# Import existing utilities
import sys
sys.path.append(str(PROJECT_ROOT / ".agent_core" / "scripts"))
from file_ops import atomic_write_json

# Import existing plugins
sys.path.append(str(PROJECT_ROOT / "tools" / "plugins"))
from aigmv_dcr.analyzer import analyze_codebase
```

---

## 10. Summary

This architecture provides a **Python FastAPI backend** with LangGraph orchestrator managing all 10 AIGMV Notebook features:

**Technology Stack:**
- **Backend:** FastAPI + Python LangGraph + CopilotKit SDK
- **Frontend:** Next.js + React + CopilotKit React hooks
- **Communication:** AG-UI protocol (HTTP/WebSocket)
- **State:** CopilotKitState (automatic streaming)
- **File Operations:** Python pathlib + aiofiles

**Key Advantages:**
- ✅ Leverages existing Python infrastructure
- ✅ Same AG-UI protocol as TypeScript version
- ✅ Clear separation: frontend (Next.js) + backend (Python)
- ✅ Both CLI and Notebook agents share same data
- ✅ Already have ChatEval test data ready
- ✅ Reference FastAPI apps available to adapt

**Critical Files to Implement:**
1. `notebook/backend/main.py` - FastAPI entry point
2. `notebook/backend/src/agent/state.py` - State schema with CopilotKitState
3. `notebook/backend/src/agent/aigmv_agent.py` - LangGraph orchestrator
4. `notebook/backend/src/utils/path_resolver.py` - Shared folder access
5. `notebook/backend/src/tools/report_generator.py` - Report generation tool
6. `notebook/backend/src/tools/context_offload.py` - Context offloading tool (NEW)
7. `app/layout.tsx` - CopilotKit provider setup (frontend)

**Next Steps:**
1. Create backend directory structure
2. Install Python dependencies (CopilotKit, LangGraph, FastAPI)
3. Implement core files (main.py, state.py, aigmv_agent.py)
4. Test backend (health check, basic routing)
5. Implement shared folder access utilities
6. Implement P0 features (Report Studio, Knowledge Hub, Context Offload)
7. Test with ChatEval data
8. Frontend integration
9. End-to-end testing

The system streamlines validation workflows through conversational AI, real-time visualization, context management, and intelligent orchestration using Python's rich ecosystem for data and ML workflows.
