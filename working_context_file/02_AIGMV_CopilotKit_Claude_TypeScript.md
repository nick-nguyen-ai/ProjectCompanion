# AIGMV Notebook - DeepAgent Orchestrator Architecture Plan

## Overview

This plan designs a single DeepAgent orchestrator to manage all 10 features of the AIGMV Notebook validation platform. The system uses **LangGraph.js** for agent orchestration, **AG-UI protocol** for agent-to-UI communication via **CopilotKit 1.50**, and delegates heavy computation to **Claude Code CLI**.

**Key Goals:**
- Streamline report/slide generation using context files
- Provide central knowledge hub for project onboarding
- Integrate AI into current validation workflow
- Enable real-time visualization of agent execution

---

## 1. System Architecture

```
┌───────────────────── Frontend (Next.js) ─────────────────────┐
│  UI Pages + CopilotKit Provider                              │
│  - useCoAgent() for agent state                              │
│  - useRenderToolCall() for tool visualization                │
│  - useCoAgentStateRender() for state rendering               │
└──────────────────────┬───────────────────────────────────────┘
                       │ AG-UI Protocol (WebSocket)
┌──────────────────────┴───────────────────────────────────────┐
│  Agent Layer: /api/agent (DeepAgent + LangGraph.js)          │
│                                                               │
│  State: {                                                     │
│    currentFeature, currentTask, toolExecutions,              │
│    dashboardState, knowledgeState, reportState,              │
│    executionTrace, messages, errors                          │
│  }                                                            │
│                                                               │
│  Tools: generate_report, search_knowledge, sync_status,      │
│         analyze_code, update_dashboard, run_workflow         │
└──────────────────────┬───────────────────────────────────────┘
                       │ Delegates heavy tasks
┌──────────────────────┴───────────────────────────────────────┐
│  Claude Code CLI (Python)                                     │
│  - /aigmv_dcr (AST analysis)                                 │
│  - /aigmv_generate_mvr (report generation)                   │
│  - /aigmv_sync (CSV parsing)                                 │
└───────────────────────────────────────────────────────────────┘

┌─────────────────── Data Layer ──────────────────────────────┐
│  Context Ledger: .agent_core/context_ledger.json             │
│  CSV Files: data_ingest/Master_Schedule.csv, Issue_Log.csv   │
│  Generated: knowledge/reports/                                │
└───────────────────────────────────────────────────────────────┘
```

**Data Flow:**
```
User Query → CopilotKit → /api/agent (DeepAgent)
  → Agent updates state → AG-UI events → Frontend re-renders
  → Agent calls tool → Tool execution rendered in UI
  → Heavy task? → Delegate to Claude CLI → Stream progress
  → Result → Update context ledger → Persist
```

---

## 2. DeepAgent Orchestrator

### Agent State Schema

**File:** `agent/state.ts`

```typescript
export const AIGMVStateAnnotation = Annotation.Root({
  currentFeature: Annotation<string | null>,
  currentTask: Annotation<Task | null>,
  toolExecutions: Annotation<ToolExecution[]>(),

  projectContext: Annotation<{
    projectName: string;
    riskTier: string;
    systemType: string;
    teamMembers: any[];
    validationPlan: any;
    systemMap: any;
  } | null>,

  dashboardState: Annotation<DashboardState>(),
  knowledgeState: Annotation<KnowledgeState>(),
  reportState: Annotation<ReportState>(),
  executionTrace: Annotation<ExecutionNode[]>(),
  messages: Annotation<Message[]>(),
  errors: Annotation<Error[]>(),
});
```

### Agent Graph

**File:** `agent/aigmv-agent.ts`

```typescript
import { StateGraph } from "@langchain/langgraph";

export function createAIGMVAgent() {
  const graph = new StateGraph(AIGMVStateAnnotation)
    .addNode("understand_intent", understandIntent)
    .addNode("route_to_feature", routeToFeature)

    // P0 Features
    .addNode("report_studio", executeReportStudio)
    .addNode("knowledge_hub", executeKnowledgeHub)
    .addNode("project_cockpit", executeProjectCockpit)
    .addNode("agent_graph", executeAgentGraph)

    // P1 Features
    .addNode("project_atlas", executeProjectAtlas)
    .addNode("workflow_runner", executeWorkflowRunner)
    .addNode("tasks_delivery", executeTasksDelivery)
    .addNode("skill_delegation", executeSkillDelegation)
    .addNode("eval_dashboard", executeEvalDashboard)
    .addNode("issues_remediation", executeIssuesRemediation)

    .addConditionalEdges("understand_intent", routeBasedOnIntent, {
      report: "report_studio",
      knowledge: "knowledge_hub",
      dashboard: "project_cockpit",
      // ... other routes
    });

  return graph.compile();
}
```

### Tool Example: Report Generator

**File:** `agent/tools/report-generator.ts`

```typescript
export const reportGeneratorTool = new StructuredTool({
  name: "generate_report",
  description: "Generate validation reports (MVR, slides, DCR)",
  schema: z.object({
    reportType: z.enum(["mvr", "slides", "dcr"]),
    author: z.string().optional(),
    includeDetailed: z.boolean().optional(),
  }),

  func: async ({ reportType, author, includeDetailed }, runManager) => {
    // Emit AG-UI event for tool start
    await runManager.handleToolStart({
      toolName: "generate_report",
      args: { reportType, author, includeDetailed },
      status: "running",
    });

    try {
      // Delegate to Claude Code CLI
      const result = await executeClaudeCommand("/aigmv_generate_mvr", {
        author: author || "Agent",
        includeDetailed: includeDetailed ?? true,
      });

      // Emit success event
      await runManager.handleToolEnd({
        toolName: "generate_report",
        result: { success: true, filePath: result.filePath },
        status: "success",
      });

      return JSON.stringify({ success: true, filePath: result.filePath });
    } catch (error) {
      await runManager.handleToolError({
        toolName: "generate_report",
        error: error.message,
        status: "error",
      });

      return JSON.stringify({ success: false, error: error.message });
    }
  },
});
```

### CLI Delegation Pattern

**File:** `agent/utils/cli-executor.ts`

```typescript
import { spawn } from "child_process";

export async function executeClaudeCommand(
  command: string,
  args?: Record<string, any>
): Promise<any> {
  return new Promise((resolve, reject) => {
    const claudeProcess = spawn("claude", [command, ...formatArgs(args)], {
      cwd: path.resolve(process.cwd(), "../../.."),
      stdio: ["inherit", "pipe", "pipe"],
    });

    let stdout = "";
    claudeProcess.stdout.on("data", (data) => {
      stdout += data.toString();
    });

    claudeProcess.on("close", (code) => {
      if (code === 0) {
        resolve(parseClaudeOutput(stdout));
      } else {
        reject(new Error(`Command failed with code ${code}`));
      }
    });
  });
}
```

**Delegate to CLI:**
- DCR Analysis (Python AST parsing)
- Data Sync (CSV parsing)
- Eval Pipeline (long-running tests)
- Large file generation

**Keep in Agent:**
- Simple queries (read context ledger)
- UI updates (dashboard metrics)
- Orchestration (routing)
- Real-time updates (streaming)

---

## 3. AG-UI Integration

### Three Rendering Patterns

**1. Tool-based Generative UI** - Render discrete tool executions

Use for: Report Studio, DCR Analysis, Project Sync

```typescript
useRenderToolCall({
  name: "generate_report",
  render: ({ status, args, result }) => (
    <ReportCard status={status} reportType={args.reportType} result={result} />
  ),
});
```

**2. Agentic Generative UI** - Render ongoing agent state

Use for: Knowledge Hub, Home Cockpit, Agent Graph

```typescript
useCoAgentStateRender<AIGMVState>({
  name: "aigmv_agent",
  render: ({ state }) => (
    <KnowledgeSearchResults results={state.knowledgeState.searchResults} />
  ),
});
```

**3. Default Tool Renderer** - Catch-all for MCP tools

```typescript
useDefaultTool({
  render: ({ toolName, status, args, result }) => (
    <DefaultToolCard toolName={toolName} status={status} result={result} />
  ),
});
```

### State Updates via AG-UI

Agent emits state updates that automatically flow to frontend:

```typescript
// In agent
await updateAgentState({
  reportState: {
    generationStage: "Analyzing validation results",
    citedSources: ["context_ledger.json"],
  },
});

// Frontend receives update automatically
const { state } = useCoAgent<AIGMVState>({ name: "aigmv_agent" });
// state.reportState automatically updated
```

---

## 4. CopilotKit Frontend Integration

### Setup

**File:** `app/layout.tsx`

```typescript
import { CopilotKit } from "@copilotkit/react-core";

export default function RootLayout({ children }) {
  return (
    <CopilotKit runtimeUrl="/api/agent">
      {children}
    </CopilotKit>
  );
}
```

### Custom Hook

**File:** `app/hooks/useAIGMVAgent.ts`

```typescript
import { useCoAgent } from "@copilotkit/react-core";

export function useAIGMVAgent() {
  const { state, setState, isRunning } = useCoAgent<AIGMVState>({
    name: "aigmv_agent",
    initialState: {
      currentFeature: null,
      dashboardState: { projectHealth: "healthy", /* ... */ },
      knowledgeState: { searchResults: [], /* ... */ },
      // ... other initial state
    },
  });

  return { state, setState, isRunning };
}
```

### Tool Renderers

**File:** `app/components/agent/ToolCallRenderer.tsx`

```typescript
export function ToolCallRenderers() {
  useRenderToolCall({
    name: "generate_report",
    render: ({ status, args, result }) => (
      <ReportCard status={status} reportType={args.reportType} result={result} />
    ),
  });

  useRenderToolCall({
    name: "search_knowledge",
    render: ({ status, args, result }) => (
      <KnowledgeSearch status={status} query={args.query} results={result} />
    ),
  });

  // Default for MCP tools
  useDefaultTool({
    render: ({ toolName, status, result }) => (
      <DefaultToolCard toolName={toolName} status={status} result={result} />
    ),
  });

  return null;
}
```

### UI Components

**File:** `app/components/agent/ReportCard.tsx`

```typescript
function ReportCard({ status, reportType, result }) {
  if (status === "running") {
    return (
      <div className="report-card generating">
        <FileText className="icon-spin" />
        <h3>Generating {reportType.toUpperCase()} Report</h3>
        <div className="progress-bar" />
      </div>
    );
  }

  if (status === "success") {
    return (
      <div className="report-card success">
        <CheckCircle />
        <h3>Report Generated</h3>
        <p>{result.filePath}</p>
        <button>Download Report</button>
      </div>
    );
  }
}
```

---

## 5. MCP Integration (Optional)

### Setup

```bash
npx copilotkit@latest init -m MCP
```

### Configuration

**File:** `copilotkit.config.json`

```json
{
  "mcp": {
    "servers": [
      {
        "name": "filesystem",
        "command": "npx",
        "args": ["-y", "@modelcontextprotocol/server-filesystem", "../../.."]
      },
      {
        "name": "git",
        "command": "npx",
        "args": ["-y", "@modelcontextprotocol/server-git", "--repository", "../../.."]
      }
    ]
  }
}
```

MCP tools automatically appear in agent capabilities. Use `useDefaultTool` to render them.

---

## 6. API Routes

### Main Agent Endpoint

**File:** `app/api/agent/route.ts`

```typescript
import { CopilotRuntime, LangGraphAdapter } from "@copilotkit/runtime";
import { createAIGMVAgent } from "@/agent/aigmv-agent";

const agent = createAIGMVAgent();

const copilotKit = new CopilotRuntime({
  agent: new LangGraphAdapter({
    graph: agent,
    agentName: "aigmv_agent",
  }),
});

export async function POST(req: NextRequest) {
  const { handleRequest } = copilotKit;
  return await handleRequest(req);
}
```

### Integration with Existing Routes

Existing API routes (`/api/project`, `/api/tasks`, etc.) continue to work. Agent can also call them as tools if needed.

---

## 7. Feature Implementations

### P0 Feature 1: Report Studio

**Tool:** `generate_report(reportType, options)`

**UI:** Tool-based Generative UI with ReportCard component

**Flow:**
1. User: "Generate MVR report"
2. Agent calls `generate_report("mvr")`
3. Tool delegates to `/aigmv_generate_mvr` CLI command
4. ReportCard shows progress in chat
5. Report generated → Download link appears

**Integration:**
- Reuses existing `/aigmv_generate_mvr` command logic
- Reads context ledger for project data
- Saves to `knowledge/reports/`

---

### P0 Feature 2: Knowledge Hub

**Tools:**
- `search_knowledge(query)` - Search context files
- `summarize_document(path)` - Summarize documents

**UI:** Agentic Generative UI with KnowledgeSearchResults component

**Flow:**
1. User: "Search for PII detection issues"
2. Agent searches across context files, reports, logs
3. Results stream to UI with relevance scores
4. User clicks result → Agent summarizes document
5. Summary appears in chat

**Implementation:**
- Search uses full-text search with relevance ranking
- LLM generates summaries on demand
- Results link to source files

---

### P0 Feature 3: Home Cockpit

**Tool:** `update_dashboard()` - Calculate project health

**State:** `dashboardState: { projectHealth, recentActivity, riskAlerts, metrics }`

**UI:** Agentic Generative UI with DashboardWidgets component

**Flow:**
1. Agent monitors context ledger for changes
2. Calculates metrics: completion rate, pass rate, open issues, days remaining
3. Assesses project health: healthy | at-risk | critical
4. Updates dashboard state
5. Home page automatically re-renders with new data

**Integration:**
- Replaces existing `/api/project` direct calls
- Uses agent state for real-time updates
- Dashboard widgets consume agent state

---

### P0 Feature 4: Agent Graph Visualizer

**State:** `executionTrace: ExecutionNode[]`

**UI:** Integrated with existing ReactFlow at `app/graph/page.tsx`

**Flow:**
1. Agent tracks execution through nodes
2. Each node execution adds to `executionTrace`
3. Graph page reads trace via `useAIGMVAgent()`
4. Active nodes highlighted in real-time
5. Users see agent's decision path visually

**Integration:**
- Updates existing graph page to use agent state
- No changes to ReactFlow setup
- Adds highlighting based on executionTrace

---

### P1 Features (Brief)

5. **Project Atlas** - `visualize_architecture()` → Generate Mermaid diagrams from system_map
6. **Workflow Runner** - `run_workflow(name)` → Delegate to CLI, stream progress
7. **Tasks & Delivery** - `get_tasks()`, `update_task()` → Integrate with existing API
8. **Skill Delegation** - `suggest_assignment(taskId)` → Match tasks with team skills
9. **Eval Dashboard** - `get_eval_results()` → Calculate metrics from validation_plan
10. **Issues & Remediation** - `suggest_remediation(issueId)` → LLM suggests fixes

---

## 8. Existing Infrastructure Integration

### Reusing Slash Commands

Pattern: Extract core logic → callable by both agent and CLI

```typescript
// Core logic (reusable)
async function generateMVRReport(options: ReportOptions) {
  // Business logic
}

// Agent tool
const tool = new StructuredTool({
  name: "generate_report",
  func: async (args) => generateMVRReport(args),
});

// CLI command (.claude/commands/aigmv_generate_mvr.md)
// Delegates to generateMVRReport
```

### Context Ledger Access

**File:** `agent/utils/context-ledger.ts`

```typescript
export async function readContextLedger(): Promise<ContextLedger> {
  const content = await fs.readFile(LEDGER_PATH, "utf-8");
  return JSON.parse(content);
}

export async function updateContextLedger(
  updateFn: (ledger: ContextLedger) => ContextLedger
): Promise<ContextLedger> {
  const ledger = await readContextLedger();
  const updated = updateFn(ledger);
  await fs.writeFile(LEDGER_PATH, JSON.stringify(updated, null, 2));
  return updated;
}
```

### File System Access

**File:** `agent/utils/file-reader.ts`

```typescript
export async function readProjectFile(relativePath: string): Promise<string> {
  const fullPath = path.resolve(projectRoot, relativePath);

  // Security: ensure path within project
  if (!fullPath.startsWith(projectRoot)) {
    throw new Error("Access denied");
  }

  return await fs.readFile(fullPath, "utf-8");
}
```

---

## 9. File Structure

```
D:\AI projects\Testing\ProjectCompanion\
│
├── .agent_core/
│   └── context_ledger.json                    # Single source of truth
│
├── .claude/commands/                          # Existing (keep)
│   ├── aigmv_dcr.md
│   ├── aigmv_generate_mvr.md
│   └── ...
│
├── tools/plugins/aigmv_dcr/                   # Existing (keep)
│   └── analyzer.py
│
└── notebook/frontend/ui_2_modern_prd_techstack/
    │
    ├── agent/                                 # NEW
    │   ├── aigmv-agent.ts                    # Main agent
    │   ├── state.ts                          # State schema
    │   ├── tools/                            # Agent tools
    │   │   ├── report-generator.ts
    │   │   ├── knowledge-search.ts
    │   │   ├── project-sync.ts
    │   │   ├── dcr-analyzer.ts
    │   │   └── dashboard-updater.ts
    │   └── utils/                            # Utilities
    │       ├── cli-executor.ts
    │       ├── context-ledger.ts
    │       └── file-reader.ts
    │
    ├── app/
    │   ├── api/agent/route.ts                # NEW: Agent endpoint
    │   ├── components/agent/                 # NEW: Agent UI
    │   │   ├── ReportCard.tsx
    │   │   ├── KnowledgeSearch.tsx
    │   │   ├── DashboardWidgets.tsx
    │   │   ├── ToolCallRenderer.tsx
    │   │   └── AgentStateRenderer.tsx
    │   ├── hooks/useAIGMVAgent.ts            # NEW: Agent hook
    │   ├── layout.tsx                        # UPDATE: Add CopilotKit
    │   ├── page.tsx                          # UPDATE: Use agent state
    │   └── graph/page.tsx                    # UPDATE: Show execution
    │
    └── package.json                          # UPDATE: Add dependencies
```

---

## 10. Implementation Phases

### Phase 1: Core Setup (2-3 days)
- Install: `@langchain/langgraph`, `@copilotkit/react-core@^1.50.0`, `@copilotkit/runtime`
- Create: `agent/state.ts`, `agent/aigmv-agent.ts`
- Create: `app/api/agent/route.ts`
- Update: `app/layout.tsx` with CopilotKitProvider
- Test: Basic echo tool

### Phase 2: Report Studio (3-4 days)
- Implement: `agent/tools/report-generator.ts`
- Implement: `agent/utils/cli-executor.ts`
- Create: `app/components/agent/ReportCard.tsx`
- Register: Tool renderer with `useRenderToolCall`
- Test: Full report generation flow

### Phase 3: Knowledge Hub (2-3 days)
- Implement: `agent/tools/knowledge-search.ts`
- Implement: `agent/utils/file-reader.ts`
- Create: `app/components/agent/KnowledgeSearch.tsx`
- Register: State renderer with `useCoAgentStateRender`
- Test: Search and summarization

### Phase 4: Cockpit + Graph (3-4 days)
- Implement: `agent/tools/dashboard-updater.ts`
- Create: `app/components/agent/DashboardWidgets.tsx`
- Update: `app/page.tsx` to use agent state
- Update: `app/graph/page.tsx` with execution trace
- Test: Real-time updates

### Phase 5: P1 Features (5-7 days)
- Implement remaining 6 features following patterns
- Add tools and UI components
- Test integration

### Phase 6: MCP (Optional, 2-3 days)
- Run: `npx copilotkit@latest init -m MCP`
- Configure: MCP servers in `copilotkit.config.json`
- Test: File system and git operations

### Phase 7: Polish (2-3 days)
- Performance optimization
- Error handling
- UX improvements
- Documentation

---

## 11. Key Design Decisions

### 1. Single DeepAgent Initially
- **Why:** Simpler to implement/debug, sufficient for current needs
- **Trade-off:** All features share context, harder to scale individually
- **Future:** Add specialists when features exceed 1000 LOC or need different LLMs

### 2. AG-UI Protocol
- **Why:** Industry standard, framework-agnostic, supports all needed features
- **Trade-off:** Dependency on CopilotKit, learning curve
- **Alternative:** Custom WebSocket (more work, harder to maintain)

### 3. Tool-based vs Agentic UI
- **Tool-based:** Discrete operations (reports, analysis) - clear start/end
- **Agentic:** Continuous state (dashboard, search results) - evolves over time
- **Result:** Hybrid approach for optimal UX

### 4. CLI Delegation
- **Delegate:** Heavy computation (DCR, sync, evals) - blocks Node.js
- **Keep in Agent:** Orchestration, UI updates, simple queries
- **Communication:** Child process with stdio/IPC

### 5. State Management
- **Agent State:** In-memory, ephemeral, reactive
- **Context Ledger:** File-based, persistent, single source of truth
- **UI State:** React, automatically updates from agent
- **Flow:** User → Agent → State → AG-UI → UI

### 6. Existing Commands
- **Pattern:** Extract core logic → reusable by agent and CLI
- **Result:** No duplication, both use validated logic
- **CLI:** Remains usable for direct access

---

## 12. Extension Points

### Adding Specialist Agents
```typescript
const reportSpecialist = createReportAgent();

function routeToFeature(state: AIGMVState) {
  if (state.currentFeature === "report_studio") {
    return reportSpecialist.invoke({ task: state.currentTask });
  }
}
```

### Adding MCP Servers
```json
{
  "mcp": {
    "servers": [
      {
        "name": "github",
        "command": "npx",
        "args": ["-y", "@modelcontextprotocol/server-github"]
      }
    ]
  }
}
```

### Adding Custom Tools
```typescript
const myTool = new StructuredTool({
  name: "my_tool",
  schema: z.object({ param: z.string() }),
  func: async ({ param }) => { /* logic */ },
});

// Register in graph
// Add UI renderer with useRenderToolCall
```

### Performance Optimization
- Cache context ledger reads (60s TTL)
- Stream large results instead of loading all
- Parallel execution for independent tasks
- Lazy load data only when needed

---

## Critical Files to Implement

1. **`agent/aigmv-agent.ts`** - Core orchestrator, state machine, routing
2. **`app/api/agent/route.ts`** - AG-UI endpoint, connects frontend to agent
3. **`agent/tools/report-generator.ts`** - Pattern for all tools, CLI delegation
4. **`app/components/agent/ToolCallRenderer.tsx`** - Rendering strategy for tools
5. **`app/layout.tsx`** - CopilotKitProvider setup, enables AG-UI

---

## Summary

This architecture provides a **single DeepAgent orchestrator** managing all 10 AIGMV Notebook features using:

- **LangGraph.js** for state machine and orchestration
- **AG-UI protocol** for real-time agent-to-UI communication
- **CopilotKit 1.50** for frontend integration
- **Hybrid Generative UI** (tool-based + agentic) for optimal UX
- **Smart delegation** to Claude Code CLI for heavy tasks
- **Clean separation** of UI, agent, CLI, and data layers
- **Extensible design** for future specialist agents and MCP integration

The system streamlines validation workflows through conversational AI, real-time visualization, and intelligent orchestration.
