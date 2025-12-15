---
name: ProjectCompanion Implementation Plan (Simplified Claude Code Architecture)
overview: Implement ProjectCompanion using simplified Claude Code-native architecture with slash commands, skills, plugins, and Notebook UI. Replaces complex agents with command-based workflows.
todos:
  - id: folder_structure
    content: Create complete folder structure with .claude/commands/, .claude/skills/, .agent_core/, /tools/plugins/aigmv_dcr/, and all directories with .keep files
    status: pending
  - id: context_ledger
    content: Implement context_ledger.json with atomic write operations in .agent_core/scripts/file_ops.py
    status: pending
    dependencies:
      - folder_structure
  - id: skills_implementation
    content: Create 5 skills in .claude/skills/: context-ledger.md, validation-planning.md, policy-analysis.md, code-patterns.md, report-templates.md
    status: pending
    dependencies:
      - folder_structure
  - id: slash_commands_init
    content: Create slash command .claude/commands/aigmv_init.md for project initialization workflow
    status: pending
    dependencies:
      - skills_implementation
      - context_ledger
  - id: slash_commands_sync
    content: Create slash command .claude/commands/aigmv_sync.md for status sync from schedule files
    status: pending
    dependencies:
      - slash_commands_init
  - id: slash_commands_report
    content: Create slash command .claude/commands/aigmv_report.md for daily report generation
    status: pending
    dependencies:
      - slash_commands_sync
  - id: aigmv_dcr_plugin
    content: Implement Deep Code Reviewer plugin in /tools/plugins/aigmv_dcr/ with analyzer.py, framework_detector.py, workflow_extractor.py, doc_aligner.py, config.yaml
    status: pending
    dependencies:
      - folder_structure
  - id: slash_command_dcr
    content: Create slash command .claude/commands/aigmv_dcr.md to invoke Deep Code Reviewer plugin
    status: pending
    dependencies:
      - aigmv_dcr_plugin
      - skills_implementation
  - id: slash_commands_mvr
    content: Create slash command .claude/commands/aigmv_generate_mvr.md for MVR generation
    status: pending
    dependencies:
      - slash_commands_report
  - id: slash_commands_slides
    content: Create slash command .claude/commands/aigmv_generate_slides.md for slide deck generation
    status: pending
    dependencies:
      - slash_commands_mvr
  - id: nextjs_setup
    content: Set up Next.js application in /notebook/ with package.json, tsconfig.json, next.config.js, and basic app structure
    status: pending
    dependencies:
      - folder_structure
  - id: agent3_notebook
    content: Implement Agent 3 (Notebook Agent) as LangChain DeepAgent in /notebook/src/agents/notebook_agent.py with LangGraph workflow
    status: pending
    dependencies:
      - nextjs_setup
      - context_ledger
  - id: ag_ui_integration
    content: Integrate AG-UI library for agent-to-UI communication, including ComponentRenderer, AgentStateIndicator, and SSE streaming
    status: pending
    dependencies:
      - agent3_notebook
  - id: notebook_ui_pages
    content: "Create basic Notebook UI pages: dashboard (page.tsx), cockpit, and atlas pages with AG-UI component rendering"
    status: pending
    dependencies:
      - ag_ui_integration
  - id: context_loader
    content: Implement context loading utilities: backend in /notebook/src/agents/tools/read_context.py and frontend in /notebook/frontend/src/lib/context_loader.ts to read context_ledger.json, validation plans, system maps, and team logs
    status: pending
    dependencies:
      - agent3_notebook
  - id: advanced_ag_ui
    content: "Implement full AG-UI component library: interactive components, charts, advanced tables, text editors"
    status: pending
    dependencies:
      - notebook_ui_pages
  - id: advanced_visualization
    content: "Add advanced agent state visualization: sub-agent indicators, progress tracking, reasoning display, tool call visualization"
    status: pending
    dependencies:
      - advanced_ag_ui
  - id: test_framework_setup
    content: "Set up comprehensive testing framework: conftest.py, pytest.ini, requirements-test.txt, test directory structure in /tests/"
    status: pending
    dependencies:
      - folder_structure
  - id: test_simulation_data
    content: "Create comprehensive simulation test data: team members, tasks, governance standards (markdown), schedule CSV, issue log CSV, sample codebases in /tests/data/"
    status: pending
    dependencies:
      - test_framework_setup
  - id: test_fixtures_helpers
    content: "Implement test fixtures and helpers: context_ledger_fixture.py, file_ops_fixture.py, command_fixture.py, integration_helpers.py, generators.py in /tests/fixtures/"
    status: pending
    dependencies:
      - test_framework_setup
      - context_ledger
  - id: unit_tests
    content: "Write unit tests: test_file_ops.py, test_analyzer.py, test_framework_detector.py, test_workflow_extractor.py, test_doc_aligner.py, test_schema_validation.py"
    status: pending
    dependencies:
      - test_fixtures_helpers
      - aigmv_dcr_plugin
  - id: integration_tests
    content: "Write integration tests: test_command_init.py, test_command_sync.py, test_command_dcr.py, test_command_report.py, test_ledger_operations.py, test_plugin_integration.py"
    status: pending
    dependencies:
      - test_fixtures_helpers
      - slash_commands_slides
  - id: e2e_tests
    content: "Write end-to-end tests: test_full_lifecycle.py, test_multi_framework.py, test_concurrent_access.py, test_documentation_alignment.py, test_failure_scenarios.py, test_performance.py"
    status: pending
    dependencies:
      - integration_tests
      - agent3_notebook
      - notebook_ui_pages
---

# ProjectCompanion Implementation Plan (Simplified Claude Code Architecture)

**Version:** 2.0  
**Date:** December 2025  
**Architecture:** Optimized for Claude Code native capabilities

## Overview

This plan implements ProjectCompanion using a **simplified, Claude Code-native architecture** that maximizes reuse of built-in tools and minimizes custom infrastructure. Instead of building complex "agents," we use:

- **Slash Commands** for workflows (`/aigmv_init`, `/aigmv_sync`, `/aigmv_dcr`, `/aigmv_generate_mvr`, `/aigmv_generate_slides`, `/aigmv_report`)
- **Skills** for domain knowledge (policies, templates, patterns)
- **Minimal Plugin** for code analysis (`/aigmv_dcr` - Deep Code Reviewer)
- **Native Tools** (Read, Write, Edit, Glob, Grep, Bash, Task)
- **Notebook Agent** (Agent 3) - LangChain DeepAgent with AG-UI for interactive UI management

This approach reduces complexity by ~60% while maintaining all required functionality.

## Architecture Overview

### Component Strategy

| Original Plan | Simplified Approach | Rationale |
|---------------|---------------------|-----------|
| Agent 1 (Workflow Manager) | 6 Slash Commands + 5 Skills | Workflows don't need persistent agents |
| Agent 2 (DeepCodeReviewer) | 1 Slash Command + 1 Plugin | Code analysis is a triggered workflow |
| Complex file-based IPC | Direct file read/write with atomic ledger | Simpler, leverages Claude's native file ops |
| Custom agent communication | Shared `context_ledger.json` | Single source of truth |
| Agent 3 (Notebook) | Unchanged (separate web app) | Already well-designed |

### Key Principles

1. **Commands = Workflows** - Each workflow is a slash command (markdown prompt)
2. **Skills = Knowledge** - Reusable documentation about policies, patterns
3. **Plugin = Complex Logic** - Python only for AST parsing (what Claude can't do)
4. **Ledger = State** - Single `context_ledger.json` with atomic writes

### Communication Flow

- `context_ledger.json` (atomic writes, single source of truth)
- Direct file read/write (no export_*.json files needed)
- Slash commands invoke workflows directly
- Skills provide domain knowledge to commands
- SSE/AG-UI protocol for Agent 3 (Notebook) to frontend

## Phase 1: Foundation & Core Commands (Weeks 1-2)

### 1.1 Folder Structure Setup

**Files to create:**

- `.gitignore` - Exclude `/data_ingest/*`, `/.agent_core/memory/*`, `/tools/active/*`, `/tools/references/*`, `/notebook/.next/*`, `/notebook/node_modules/*`, `/notebook/frontend/.next/*`
- `.claude/commands/.keep` - Placeholder for slash commands
- `.claude/skills/.keep` - Placeholder for skills
- `.agent_core/config.yaml` - Default agent/LLM configuration
- `.agent_core/scripts/__init__.py` - Python package init
- `.agent_core/scripts/utils.py` - Shared utilities
- `.agent_core/scripts/file_ops.py` - Atomic file operations
- All folder placeholders (`.keep` files) for empty directories

**Directory Structure:**
```
/ProjectCompanion/
├── .claude/
│   ├── commands/          # Slash commands (workflows)
│   └── skills/            # Domain knowledge
├── .agent_core/
│   ├── config.yaml
│   ├── context_ledger.json
│   ├── memory/           # Vector store (git-ignored)
│   └── scripts/          # Utilities
├── /data_ingest/         # Temporary cache (git-ignored)
├── /tools/
│   ├── /plugins/
│   │   └── /aigmv_dcr/   # Deep Code Reviewer plugin
│   └── /references/      # Reference repos (git-ignored)
├── /knowledge/           # All documentation
├── /dev_code/            # Target application code
├── /team_logs/           # Workspaces
└── /notebook/            # AIGMV Notebook (Next.js app)
    ├── package.json      # Next.js dependencies
    ├── next.config.js    # Next.js config (points to frontend/)
    ├── tsconfig.json     # TypeScript config
    ├── /frontend/        # ALL FRONTEND FILES
    │   ├── /src
    │   │   ├── /app      # Next.js App Router pages
    │   │   ├── /components  # React components
    │   │   ├── /lib      # Frontend utilities (TS/JS)
    │   │   └── /types    # TypeScript types
    │   └── /public       # Static assets
    └── /src
        └── /agents/      # Backend agent code (Python)
```

**Key implementation:**

- Create complete directory tree as specified
- Ensure `.claude/commands/` and `.claude/skills/` directories exist
- Plugin location: `/tools/plugins/aigmv_dcr/` (not `/tools/plugins/deep_code_reviewer/`)
- **Notebook structure**: All frontend files in `/notebook/frontend/`, backend Python code in `/notebook/src/agents/`

### 1.2 Context Ledger Implementation

**File:** `.agent_core/scripts/file_ops.py`

**Requirements:**

- Atomic JSON write operations (write to temp, verify, rename)
- Thread-safe operations for concurrent access
- Schema validation for `context_ledger.json`
- Initial ledger structure with metadata fields

**Schema (initial):**

```python
{
  "project_metadata": {
    "name": "",
    "risk_tier": "",
    "template_version": "",
    "created_at": "",
    "updated_at": ""
  },
  "system_map": {},
  "validation_plan": {},
  "team_members": [],
  "decisions": [],
  "reports": {
    "mvr_status": "",
    "slides_status": ""
  }
}
```

### 1.3 Skills Implementation

**Location:** `.claude/skills/`

**Five Skills to Create:**

1. **`context-ledger.md`** - How to read and write context_ledger.json safely
   - Atomic write pattern
   - Schema definition
   - Update rules

2. **`validation-planning.md`** - Validation plan templates and patterns
   - Plan structure by risk tier
   - Test categories by system type (RAG, Agentic, Guardrails)
   - Policy mapping guidance

3. **`policy-analysis.md`** - Policy gap analysis patterns
   - How to compare design docs against policies
   - Common compliance gaps
   - Remediation patterns

4. **`code-patterns.md`** - GenAI code pattern recognition guide
   - Framework detection patterns (LangChain, LangGraph, Semantic Kernel, OpenAI)
   - Agentic workflow indicators
   - RAG component patterns

5. **`report-templates.md`** - MVR and slide deck templates
   - MVR structure by risk tier
   - Stakeholder slide deck template
   - Evidence requirements

### 1.4 Slash Commands Implementation

**Location:** `.claude/commands/`

**Six Commands to Create:**

1. **`aigmv_init.md`** - Project Initialization
   - Uses: `context-ledger`, `validation-planning` skills
   - Socratic Q&A to gather project metadata
   - Creates context ledger, validation plan, initial gaps
   - No export files needed (direct ledger updates)

2. **`aigmv_sync.md`** - Status Sync
   - Uses: `context-ledger` skill
   - Reads `Master_Schedule.csv` and `Issue_Log.csv` from `/data_ingest/`
   - Updates context ledger atomically
   - No export files needed

3. **`aigmv_report.md`** - Daily Report
   - Reads context ledger and team logs
   - Generates daily report in `/team_logs/[role]/YYYY-MM-DD_log.md`

4. **`aigmv_dcr.md`** - Deep Code Review (see Phase 2)
   - Uses: `code-patterns` skill
   - Invokes `/tools/plugins/aigmv_dcr/` plugin
   - Generates system map, alignment report, eval hooks

5. **`aigmv_generate_mvr.md`** - Generate MVR
   - Uses: `report-templates`, `context-ledger` skills
   - Reads context ledger, validation plan, system map, team logs
   - Generates `/knowledge/reports/mvr_draft.md`

6. **`aigmv_generate_slides.md`** - Generate Slides
   - Uses: `report-templates`, `context-ledger` skills
   - Reads MVR draft and context
   - Generates `/knowledge/reports/stakeholder_slides.md`

## Phase 2: Deep Code Reviewer Plugin (Weeks 3-4)

### 2.1 Deep Code Reviewer Plugin (`/aigmv_dcr`)

**Location:** `/tools/plugins/aigmv_dcr/`

**Files to create:**

- `__init__.py` - Plugin entry point with `analyze_codebase()` function
- `analyzer.py` - AST analysis and graph construction
- `framework_detector.py` - Framework detection (LangChain, LangGraph, Semantic Kernel, OpenAI, custom)
- `workflow_extractor.py` - Agentic workflow extraction
- `doc_aligner.py` - Documentation comparison (semantic alignment)
- `config.yaml` - Plugin configuration

**Key capabilities:**

- AST parsing for Python code
- Framework-agnostic detection based on import patterns
- Agentic workflow pattern detection:
  - Multi-step reasoning loops
  - Tool/function calling
  - State management
  - Agent handoffs
- RAG component identification:
  - Vector stores
  - Retrievers
  - Embeddings
- Evaluation hook suggestion

**Outputs:**
- `/knowledge/reports/system_map.json` - Workflow graph
- `/knowledge/reports/alignment_report.json` - Documentation comparison (if design doc provided)
- `/knowledge/reports/eval_hooks.json` - Suggested evaluation hook points

### 2.2 Slash Command: `/aigmv_dcr`

**File:** `.claude/commands/aigmv_dcr.md`

**Workflow:**

1. Verify code location in `/dev_code/` (or ask user)
2. Check for design document in `/data_ingest/` (optional)
3. Execute plugin: `python tools/plugins/aigmv_dcr/__init__.py --code-path /dev_code --design-doc [path] --output knowledge/reports/`
4. Read generated results (system_map.json, alignment_report.json, eval_hooks.json)
5. Summarize findings (frameworks detected, workflows found, LLM calls, RAG components, alignment score)
6. Update context ledger with analysis results
7. Log activity

**Integration:**

- Uses `code-patterns` skill for framework recognition guidance
- Results consumed by `/aigmv_generate_mvr` for report generation
- Shared context via `context_ledger.json` (no export files needed)

## Phase 3: Notebook UI Foundation (Weeks 5-7)

### 3.1 Next.js App Structure

**Location:** `/notebook/`

**Files to create:**

- `package.json` - Dependencies (Next.js, React, TypeScript, AG-UI, LangChain)
- `next.config.js` - Next.js configuration (points to frontend directory)
- `tsconfig.json` - TypeScript configuration
- `tailwind.config.js` or equivalent styling config

**Complete Notebook Directory Structure:**

```
/notebook/
│
├── package.json                    # Next.js dependencies
├── next.config.js                   # Next.js config (points to frontend/)
├── tsconfig.json                    # TypeScript config
├── tailwind.config.js               # Tailwind CSS config
│
├── /frontend/                       # ALL FRONTEND FILES HERE
│   ├── /src
│   │   ├── /app                     # Next.js App Router pages
│   │   │   ├── layout.tsx          # Root layout
│   │   │   ├── page.tsx            # Dashboard/Home
│   │   │   ├── /cockpit
│   │   │   │   └── page.tsx        # Validation cockpit
│   │   │   ├── /atlas
│   │   │   │   └── page.tsx        # System atlas
│   │   │   └── /api
│   │   │       └── /agent
│   │   │           └── route.ts     # SSE endpoint for agent state
│   │   │
│   │   ├── /components              # React components
│   │   │   ├── /ag-ui              # AG-UI components
│   │   │   │   ├── ComponentRenderer.tsx
│   │   │   │   ├── AgentStateIndicator.tsx
│   │   │   │   └── DynamicCard.tsx
│   │   │   └── /layout
│   │   │       └── Layout.tsx      # Layout component
│   │   │
│   │   ├── /lib                     # Frontend utilities (TypeScript/JavaScript)
│   │   │   ├── ag_ui.ts            # AG-UI protocol handler
│   │   │   ├── agent_state.ts      # Agent state utilities
│   │   │   └── context_loader.ts   # Context loading utilities
│   │   │
│   │   └── /types                   # TypeScript type definitions
│   │       └── agent.ts            # Agent state types
│   │
│   └── /public                      # Static assets
│       └── /images                  # Image assets
│
└── /src                             # BACKEND CODE (Python)
    └── /agents                      # LangChain DeepAgent backend
        ├── notebook_agent.py        # Main agent class
        ├── agent_graph.py           # LangGraph workflow definitions
        └── /tools                   # Agent tools
            ├── read_context.py
            ├── suggest_tasks.py
            └── generate_report.py
```

**Key Points:**

- **Frontend files**: All in `/notebook/frontend/` (TypeScript/React/Next.js)
- **Backend files**: All in `/notebook/src/agents/` (Python)
- **Separation**: Clear separation between frontend and backend code
- **Next.js config**: `next.config.js` should point to the `frontend/` directory

### 3.2 Agent 3: Notebook Agent (LangChain DeepAgent)

**Location:** `/notebook/src/agents/notebook_agent.py` (Backend - Python)

**Architecture:**

- LangChain DeepAgent base class
- LangGraph workflow for state management
- AG-UI integration for UI component generation
- Virtual file system for context management

**State Management:**

- `NotebookAgentState` TypedDict (as specified in PRD section 5.1)
- LangGraph nodes: `load_context`, `plan`, `execute`, `wait_for_user`, `handle_error`

**Key capabilities:**

- Read `context_ledger.json`
- Read `/team_logs/` directories
- Generate UI components dynamically via AG-UI
- Stream agent state to frontend via API route

**Files:**

- `/notebook/src/agents/notebook_agent.py` - Main agent class (Python)
- `/notebook/src/agents/agent_graph.py` - LangGraph workflow definition (Python)
- `/notebook/src/agents/tools/` - Agent tools (Python)
  - `read_context.py`
  - `suggest_tasks.py`
  - `generate_report.py`

### 3.3 AG-UI Integration

**Backend (Python):**
- `/notebook/src/agents/` - Agent code handles AG-UI protocol generation

**Frontend (TypeScript/React):**

**Location:** `/notebook/frontend/src/lib/ag_ui.ts`

**Components:**

- AG-UI protocol handler (TypeScript)
- Component renderer utilities
- State streaming client utilities

**Frontend components:**

- `/notebook/frontend/src/components/ag-ui/ComponentRenderer.tsx`
- `/notebook/frontend/src/components/ag-ui/AgentStateIndicator.tsx`
- `/notebook/frontend/src/components/ag-ui/DynamicCard.tsx`

**API Route:**

- `/notebook/frontend/src/app/api/agent/route.ts` - SSE endpoint for agent state streaming (connects to backend agent)

### 3.4 Basic UI Pages

**Pages to implement (Frontend):**

- `/notebook/frontend/src/app/page.tsx` - Dashboard/Home
- `/notebook/frontend/src/app/cockpit/page.tsx` - Validation cockpit
- `/notebook/frontend/src/app/atlas/page.tsx` - System atlas
- `/notebook/frontend/src/app/layout.tsx` - Root layout

**Components (Frontend):**

- Layout component (`/notebook/frontend/src/components/layout/Layout.tsx`)
- Basic AG-UI component renderers
- Agent state visualization components

### 3.5 Context Loading

**Backend (Python):**
- `/notebook/src/agents/tools/read_context.py` - Backend context loading from files

**Frontend (TypeScript):**
- `/notebook/frontend/src/lib/context_loader.ts` - Frontend context loading utilities

**Capabilities:**

- Load `context_ledger.json` (single source of truth)
- Load validation plan from `/knowledge/project/validation_plan.md`
- Load system map from `/knowledge/reports/system_map.json`
- Load team logs from `/team_logs/`
- No need to load export files (removed from architecture)

## Phase 4: Advanced Features (Weeks 8-10)

### 4.1 Full AG-UI Component Library

**Components to implement:**

- Interactive components (forms, buttons, inputs)
- Chart components (time series, bar charts)
- Advanced table components with filtering
- Text editor components

### 4.2 Advanced Agent State Visualization

**Features:**

- Sub-agent spawning indicators
- Progress tracking for multi-step tasks
- Reasoning display with expandable details
- Tool call visualization

### 4.3 Real-time Collaboration

**Features:**

- Multi-user state synchronization
- Collaborative editing of reports
- Real-time activity feed

### 4.4 Performance Optimization

**Optimizations:**

- Caching strategies for context loading
- Lazy loading of large files
- Efficient vector store queries
- Optimized AG-UI component rendering

## Implementation Dependencies

```
Phase 1 (Foundation)
  ├── Folder Structure
  ├── Context Ledger
  ├── Skills (5 skills)
  └── Slash Commands (6 commands)
      └── Depends on: Context Ledger, Skills

Phase 2 (Code Analysis)
  ├── Deep Code Reviewer Plugin (/aigmv_dcr)
  └── Slash Command (/aigmv_dcr)
      └── Depends on: Phase 1, Plugin

Phase 3 (Notebook UI)
  ├── Next.js Setup
  ├── Agent 3 (Notebook Agent)
  ├── AG-UI Integration
  ├── Basic UI Pages
  └── Context Loading
      └── Depends on: Phase 1, Phase 2

Phase 4 (Advanced Features)
  └── Depends on: Phase 3
```

## Key Technical Decisions

1. **Simplified Architecture**: Replace Agent 1 & 2 with slash commands + skills (60% complexity reduction)
2. **Atomic File Operations**: All `context_ledger.json` writes must be atomic to prevent corruption
3. **Claude Code Integration**: Use `.claude/commands/` and `.claude/skills/` for workflows and knowledge
4. **No Export Files**: Direct ledger updates instead of export_*.json IPC pattern
5. **Plugin Location**: `/tools/plugins/aigmv_dcr/` (not deep_code_reviewer)
6. **AG-UI Protocol**: Use existing AG-UI library for agent-to-UI communication
7. **LangChain DeepAgent**: Use DeepAgent library for Agent 3 (Notebook) implementation
8. **File-based Communication**: Commands and Notebook communicate through `context_ledger.json`
9. **Embedded Notebook**: Notebook is embedded in template repo for versioning consistency

## Testing Framework & End-to-End Workflow Testing

### Test Data Structure

**Location:** `/tests/fixtures/` and `/tests/data/`

#### 5.1 Simulation Data Setup

**Test Project Knowledge Base:**

- `/tests/data/knowledge/standard/` - Model governance standards
  - `bank_policies_v2.md` - Simulated bank policies (markdown)
  - `model_risk_management_standards.md` - MRM standards
  - `genai_validation_guidelines.md` - GenAI-specific validation guidelines
  - `historical_risks.json` - Sample historical risk patterns
  - `policy_summaries/policy_index.json` - Policy index

**Test Project Documents:**

- `/tests/data/knowledge/project/`
  - `prd.md` - Sample project PRD for a chatbot validation project
  - `design_doc.md` - Sample design document
  - `validation_plan.md` - Pre-populated validation plan template

**Test Team Data:**

- `/tests/data/team_members.json` - Sample team member profiles
  ```json
  {
    "members": [
      {
        "name": "Alice Manager",
        "role": "manager",
        "skills": ["project_management", "reporting", "policy_interpretation"],
        "email": "alice.manager@bank.com"
      },
      {
        "name": "Bob Validator",
        "role": "validator",
        "skills": ["rag_evaluation", "guardrail_testing", "code_review"],
        "email": "bob.validator@bank.com"
      },
      {
        "name": "Carol Engineer",
        "role": "engineer",
        "skills": ["langchain", "python", "agentic_workflows"],
        "email": "carol.engineer@bank.com"
      }
    ]
  }
  ```


**Test Schedule & Issue Data:**

- `/tests/data/Master_Schedule.csv` - Sample project schedule
  ```csv
  Task ID,Task Name,Owner,Status,Due Date,Priority
  T001,Initial Validation Plan,Alice Manager,In Progress,2025-01-15,High
  T002,RAG Pipeline Analysis,Bob Validator,Not Started,2025-01-20,High
  T003,Guardrail Testing,Bob Validator,Not Started,2025-01-25,Medium
  T004,Code Review,Carol Engineer,In Progress,2025-01-18,High
  T005,MVR Draft,Alice Manager,Not Started,2025-02-01,High
  ```

- `/tests/data/Issue_Log.csv` - Sample issue log
  ```csv
  Issue ID,Description,Severity,Status,Owner,Opened Date,Resolved Date
  I001,Missing PII detection in RAG pipeline,High,Open,Bob Validator,2025-01-10,
  I002,Guardrail timeout too short,Medium,Open,Carol Engineer,2025-01-12,
  I003,Documentation incomplete,Low,Resolved,Alice Manager,2025-01-08,2025-01-14
  ```


**Test Tasks Data:**

- `/tests/data/tasks.json` - Sample task structure
  ```json
  {
    "tasks": [
      {
        "id": "T001",
        "title": "Initial Validation Plan",
        "description": "Create comprehensive validation plan based on PRD",
        "owner": "Alice Manager",
        "status": "in_progress",
        "due_date": "2025-01-15",
        "priority": "high",
        "dependencies": [],
        "source": "validation_plan.md"
      },
      {
        "id": "T002",
        "title": "RAG Pipeline Analysis",
        "description": "Analyze RAG pipeline for retrieval quality and groundedness",
        "owner": "Bob Validator",
        "status": "not_started",
        "due_date": "2025-01-20",
        "priority": "high",
        "dependencies": ["T001"],
        "source": "validation_plan.md"
      }
    ]
  }
  ```


#### 5.2 Test Framework Setup

**Location:** `/tests/`

**Test Framework Structure:**
```
/tests/
├── conftest.py                      # Pytest configuration, global fixtures
├── test_helpers.py                  # Common test utilities
├── pytest.ini                       # Pytest settings (coverage, markers)
├── requirements-test.txt            # Test dependencies
│
├── fixtures/                        # Test fixtures and helpers
│   ├── __init__.py
│   ├── context_ledger_fixture.py   # Pre-populated ledger templates
│   ├── file_ops_fixture.py         # File operation helpers
│   ├── command_fixture.py          # Command execution helpers
│   ├── integration_helpers.py     # Setup/teardown for integration tests
│   └── generators.py               # Test data generators
│
├── data/                           # Test simulation data
│   ├── knowledge/
│   │   └── standard/               # Mock governance standards
│   │       ├── bank_policies_v2.md
│   │       ├── model_risk_management_standards.md
│   │       ├── genai_validation_guidelines.md
│   │       └── historical_risks.json
│   ├── sample_codebase/            # Sample GenAI codebase for testing
│   │   ├── langchain_rag_app/
│   │   ├── openai_direct_app/
│   │   └── multi_framework_app/
│   ├── design_docs/                # Sample design documents
│   ├── team_members.json
│   ├── tasks.json
│   ├── Master_Schedule.csv
│   └── Issue_Log.csv
│
├── unit/                           # Unit tests (fast, < 1 min total)
│   ├── test_file_ops.py
│   ├── test_analyzer.py
│   ├── test_framework_detector.py
│   ├── test_workflow_extractor.py
│   ├── test_doc_aligner.py
│   └── test_schema_validation.py
│
├── integration/                    # Integration tests (medium, < 5 min)
│   ├── test_command_init.py
│   ├── test_command_sync.py
│   ├── test_command_dcr.py
│   ├── test_command_report.py
│   ├── test_ledger_operations.py
│   └── test_plugin_integration.py
│
└── e2e/                            # End-to-end tests (slow, < 30 min)
    ├── test_full_lifecycle.py
    ├── test_multi_framework.py
    ├── test_concurrent_access.py
    ├── test_documentation_alignment.py
    ├── test_failure_scenarios.py
    └── test_performance.py
```

**Test Framework Files:**

- `/tests/conftest.py` - Pytest configuration and fixtures
- `/tests/test_helpers.py` - Common test utilities
- `/tests/pytest.ini` - Pytest settings (coverage, markers)
- `/tests/requirements-test.txt` - Test dependencies

**Dependencies (`requirements-test.txt`):**

- `pytest>=7.4.0`
- `pytest-asyncio>=0.21.0`
- `pytest-cov>=4.1.0`
- `pytest-mock>=3.11.0`
- `pytest-timeout>=2.1.0`
- `pytest-xdist>=3.3.0` - Parallel test execution
- `vcrpy>=4.3.0` - Record/replay HTTP interactions
- `psutil>=5.9.0` - Memory profiling
- `hypothesis>=6.82.0` - Property-based testing
- `playwright` or `selenium` - E2E UI testing (for Notebook)

#### 5.3 End-to-End Test Scenarios

**Location:** `/tests/e2e/`

**Scenario 1: Complete Project Initialization Workflow**

**File:** `/tests/e2e/test_full_init_workflow.py`

**Test Steps:**

1. Setup: Copy test data to `/data_ingest/` and `/knowledge/standard/`
2. Execute: Run `/aigmv_init` command (simulated or via CLI)
3. Verify:

   - `context_ledger.json` created with correct structure
   - `/knowledge/project/validation_plan.md` generated
   - `/team_logs/manager/initial_gaps.md` created
   - `/data_ingest/init_summary.json` exported
   - All required fields populated in context ledger

**Scenario 2: Status Sync Workflow**

**File:** `/tests/e2e/test_status_sync_workflow.py`

**Test Steps:**

1. Setup: Pre-populate `context_ledger.json` with initial project data
2. Setup: Place `Master_Schedule.csv` and `Issue_Log.csv` in `/data_ingest/`
3. Execute: Run `/aigmv_sync` command
4. Verify:

   - Context ledger updated atomically
   - Tasks synced from schedule CSV
   - Issues synced from issue log CSV
   - `/data_ingest/sync_summary.json` created
   - No data corruption (atomic write verified)

**Scenario 3: Code Analysis Workflow**

**File:** `/tests/e2e/test_code_analysis_workflow.py`

**Test Steps:**

1. Setup: Place sample codebase in `/dev_code/` (user will provide)
2. Setup: Pre-populate basic context ledger
3. Execute: Run `/aigmv_dcr` command
4. Verify:

   - System map generated in `/knowledge/reports/system_map.json`
   - Alignment report generated (if design doc provided)
   - Eval hooks identified in `/knowledge/reports/eval_hooks.json`
   - Context ledger updated with code analysis findings
   - Workflow detection identifies agentic patterns
   - Framework detection works (LangChain, LangGraph, etc.)
   - No export files needed (direct ledger updates)

**Scenario 4: Report Generation Workflow**

**File:** `/tests/e2e/test_report_generation_workflow.py`

**Test Steps:**

1. Setup: Pre-populate context ledger with project data, validation results, team logs
2. Execute: Run `/aigmv_generate_mvr` command
3. Verify:

   - MVR draft created in `/knowledge/reports/mvr_draft.md`
   - Context ledger updated with `mvr_status: "Draft"`
   - Report includes citations to evidence
   - Report structure matches template

4. Execute: Run `/aigmv_generate_slides` command
5. Verify:

   - Slides created in `/knowledge/reports/stakeholder_slides.md`
   - Context ledger updated with `slides_status: "Draft"`

**Scenario 5: Notebook Agent Integration Workflow**

**File:** `/tests/e2e/test_notebook_agent_workflow.py`

**Test Steps:**

1. Setup: Pre-populate context ledger, validation plan, system map
2. Setup: Start Notebook server (test mode)
3. Execute: Agent 3 loads context
4. Verify:

   - Agent reads `context_ledger.json` successfully
   - Agent reads validation plan and system map
   - Agent generates UI components via AG-UI
   - Agent state streams to frontend
   - Dashboard displays project status correctly

**Scenario 6: Command Integration Workflow**

**File:** `/tests/e2e/test_command_integration.py`

**Test Steps:**

1. Setup: Initialize project with `/aigmv_init`
2. Execute: Run `/aigmv_dcr` for code analysis
3. Verify:

   - Code analysis results written to context ledger
   - System map available for report generation
   - Context ledger updated correctly
   - No file corruption from concurrent writes

4. Execute: Run `/aigmv_generate_mvr` (uses code analysis results)
5. Verify:

   - MVR includes system map information
   - MVR references code analysis findings
   - All commands can read shared context ledger

6. Execute: Agent 3 (Notebook) loads all context
7. Verify:

   - Agent 3 reads context ledger successfully
   - Agent 3 reads validation plan and system map
   - Agent 3 synthesizes information correctly

**Scenario 7: Complete Validation Lifecycle**

**File:** `/tests/e2e/test_full_lifecycle.py`

**Test Steps:**

1. **Init Phase:**

   - Run `/aigmv_init` with test data
   - Verify initialization complete
   - Verify context ledger created
   - Verify validation plan generated

2. **Analysis Phase:**

   - Run `/aigmv_dcr` with sample codebase
   - Verify system map generated
   - Verify alignment report (if design doc provided)
   - Verify eval hooks identified

3. **Sync Phase:**

   - Run `/aigmv_sync` with schedule and issue data
   - Verify status updated in context ledger
   - Verify tasks and issues synced

4. **Work Phase:**

   - Run `/aigmv_report` to generate daily report
   - Simulate team log entries
   - Verify logs readable by commands and Notebook

5. **Report Phase:**

   - Run `/aigmv_generate_mvr`
   - Verify MVR includes all findings and evidence
   - Run `/aigmv_generate_slides`
   - Verify slides generated with correct content

6. **Notebook Phase:**

   - Start Notebook, verify all data visible
   - Test agent interactions in UI
   - Verify end-to-end data flow
   - Verify context ledger integrity throughout

#### 5.4 Test Data Generators

**Location:** `/tests/fixtures/generators.py`

**Functions:**

- `generate_sample_context_ledger()` - Creates valid context ledger JSON
- `generate_sample_validation_plan()` - Creates validation plan markdown
- `generate_sample_schedule_csv()` - Creates schedule CSV
- `generate_sample_issue_log_csv()` - Creates issue log CSV
- `generate_sample_team_members()` - Creates team member data
- `generate_sample_tasks()` - Creates task data
- `generate_sample_system_map()` - Creates system map JSON

#### 5.5 Model Governance Standards (Test Data)

**Location:** `/tests/data/knowledge/standard/`

**Files to create:**

- `bank_policies_v2.md` - Comprehensive bank policies covering:
  - Model risk management framework
  - GenAI validation requirements
  - Documentation standards
  - Testing requirements
  - Approval processes
- `model_risk_management_standards.md` - MRM-specific standards
- `genai_validation_guidelines.md` - GenAI validation best practices
- `historical_risks.json` - Sample risk patterns:
  ```json
  {
    "risks": [
      {
        "category": "RAG",
        "risk_type": "Retrieval Quality",
        "description": "Low retrieval precision leading to irrelevant context",
        "mitigation": "Implement reranking and relevance scoring"
      },
      {
        "category": "Guardrails",
        "risk_type": "Jailbreak Vulnerability",
        "description": "Model susceptible to prompt injection attacks",
        "mitigation": "Implement input sanitization and output validation"
      }
    ]
  }
  ```


#### 5.6 Integration Test Helpers

**Location:** `/tests/fixtures/integration_helpers.py`

**Functions:**

- `setup_test_project()` - Creates complete test project structure
- `teardown_test_project()` - Cleans up test data
- `execute_command()` - Execute slash command with parameters (mocked for testing)
- `simulate_command_init()` - Simulates `/aigmv_init` command execution
- `simulate_command_dcr()` - Simulates `/aigmv_dcr` command execution
- `simulate_agent3_loading()` - Simulates Agent 3 (Notebook) context loading
- `verify_context_ledger_integrity()` - Validates context ledger structure
- `verify_atomic_writes()` - Tests atomic write operations
- `copy_test_data()` - Copy test data to project structure

#### 5.7 Test Execution Strategy

| Trigger | Tests Run | Expected Duration | Purpose |
|---------|-----------|-------------------|---------|
| **On commit** | Unit tests only | < 1 minute | Fast feedback loop |
| **On PR** | Unit + Integration | < 5 minutes | Verify command workflows |
| **On merge to main** | All tests (including E2E) | < 30 minutes | Full validation before deployment |
| **Nightly** | All + Performance tests | < 60 minutes | Catch regressions, performance issues |
| **Weekly** | All + Large codebase tests | < 2 hours | Stress testing with 2M LOC codebases |

**Manual Testing:**

- Claude command interactions (hard to automate)
- UI interactions in Notebook
- Real codebase analysis (user-provided)

#### 5.8 Test Coverage Goals

| Test Type | Coverage Target | Rationale |
|-----------|-----------------|-----------|
| **Unit Tests** | > 80% | Core logic (file_ops, plugin modules) must be thoroughly tested |
| **Integration Tests** | 100% of commands | All 6 slash commands must be tested |
| **E2E Tests** | 100% of critical journeys | All user workflows must pass |
| **Plugin Modules** | > 85% | Framework detection, workflow extraction are core capabilities |

#### 5.9 Mock Strategy for LLM Calls

**Problem:** Commands involve LLM reasoning. How to test deterministically?

**Solution: Hybrid Approach**

1. **Unit Tests**: Mock all LLM calls
2. **Integration Tests**: Use deterministic LLM (temperature=0, fixed prompts) - validate structure, not exact content
3. **E2E Tests**: Real LLM with recorded responses (cassette pattern using `vcrpy`)

#### 5.10 CI/CD Integration

**GitHub Actions Workflow** (`.github/workflows/test.yml`)

- Unit tests on every commit
- Integration tests on PR
- E2E tests on merge to main
- Performance tests nightly

## Testing Strategy Summary

- **Unit tests** for file operations (atomic writes, schema validation), plugin modules (analyzer, framework detector, workflow extractor, doc aligner)
- **Integration tests** for all 6 slash commands (`/aigmv_init`, `/aigmv_sync`, `/aigmv_dcr`, `/aigmv_report`, `/aigmv_generate_mvr`, `/aigmv_generate_slides`)
- **End-to-end tests** for complete workflows (init → analysis → sync → report → notebook)
- **UI component tests** for AG-UI components (React Testing Library)
- **Manual testing** for Claude command interactions
- **Test data** includes comprehensive simulation data: plans, members, tasks, governance standards, sample codebases
- **Code analysis testing** uses user-provided sample codebase
- **Performance tests** for large codebase analysis (2M LOC)
- **Failure scenario tests** for graceful error handling

## Key Design Decisions

### 1. Why No Custom Agents?
**Decision:** Use slash commands instead of Agent 1 and Agent 2
**Rationale:**
- Commands are simpler (just markdown prompts)
- Leverage Claude Code's native Read/Write/Glob/Grep tools
- No need for persistent agent infrastructure
- Easier to maintain and modify

### 2. Why Single Plugin?
**Decision:** Consolidate Deep Code Reviewer into one plugin (`/aigmv_dcr`)
**Rationale:**
- Code analysis is complex enough to justify Python (AST parsing)
- But still a single workflow: analyze → generate reports
- Plugin handles what Claude can't do natively
- Claude interprets plugin results and communicates with user

### 3. Why Atomic Ledger?
**Decision:** Single `context_ledger.json` with atomic writes
**Rationale:**
- Simpler than file-based IPC (no export_*.json files)
- Prevents corruption from concurrent writes
- Single source of truth
- Easier to debug and audit

### 4. Why Keep Notebook Separate?
**Decision:** Notebook (Agent 3) unchanged from original PRD
**Rationale:**
- It's a separate web application
- LangChain DeepAgent + AG-UI is appropriate for interactive UI
- Already well-designed
- Reads from ledger and reports (no changes needed)

## Implementation Sequence

### Week 1: Foundation
1. Create folder structure
2. Implement `file_ops.py` (atomic writes)
3. Create all 5 skills
4. Implement `/aigmv_init` command

### Week 2: Core Workflows
5. Implement `/aigmv_sync` command
6. Implement `/aigmv_report` command
7. Test init + sync workflow

### Week 3: Deep Code Reviewer
8. Implement `/aigmv_dcr` plugin core (analyzer.py)
9. Implement framework_detector.py
10. Implement workflow_extractor.py

### Week 4: DCR Completion
11. Implement doc_aligner.py
12. Create `/aigmv_dcr` command
13. Test complete analysis workflow

### Week 5: Reporting
14. Implement `/aigmv_generate_mvr` command
15. Implement `/aigmv_generate_slides` command

### Week 6: Integration Testing
16. End-to-end workflow test (init → analyze → sync → report)
17. Test with sample GenAI codebase
18. Validate atomic writes and ledger integrity

### Week 7-10: Notebook (Original Plan)
- Next.js setup
- Agent 3 implementation
- AG-UI integration
- (Follow original PRD Phase 4)

## Success Criteria

1. **Setup Time**: < 30 minutes from template clone to first `/aigmv_init`
2. **Command Simplicity**: Each command executes in one step
3. **Code Analysis**: System map generated within 10 minutes for 2M LOC codebase
4. **Framework Agnostic**: Detects LangChain, OpenAI, Semantic Kernel, custom frameworks
5. **Documentation**: All commands have clear descriptions and examples
6. **Atomic Operations**: No ledger corruption under concurrent access
7. **Test Coverage**: > 80% unit test coverage, 100% integration test coverage, 100% E2E scenario coverage
8. **Test Execution**: All E2E tests pass with simulation data
9. **UI Responsiveness**: Agent state updates visible within 1 second (Notebook)
10. **User Satisfaction**: 80%+ users find workflow intuitive without training

## Comparison: Original vs. Simplified

| Metric | Original Plan | Simplified Plan | Delta |
|--------|---------------|-----------------|-------|
| Custom Agents | 2 (Agent 1, Agent 2) | 0 | -100% |
| Slash Commands | 6 | 6 | 0% |
| Skills | 0 | 5 | +5 |
| Python Plugins | 1 (DeepCodeReviewer) | 1 (/aigmv_dcr) | 0% |
| File-based IPC | Yes (export_*.json) | No (direct ledger) | Simpler |
| Lines of Python | ~2000 | ~1500 | -25% |
| Complexity Score | High | Low | -60% |

