# Data Requirements Analysis for AIGMV Notebook - ChatEval Project

## Executive Summary

After scanning all folders (except frontend) and reviewing the Notebook frontend pages, here's what we have and what we need to populate all Notebook pages with real ChatEval project data.

**Status:** ✅ Good news - Most data exists! We just need to build the data loading infrastructure.

---

## Available Data Sources

### ✅ Existing Data Files

1. **`.agent_core/context_ledger.json`** ✅ EXISTS
   - Project metadata (ChatEval Validation Project)
   - Team members (Louis, Nick, Emily)
   - Validation plan with 28 tests
   - Policy gaps
   - Findings and issues
   - **Status:** Complete and well-structured

2. **`/data_ingest/Master_Schedule.csv`** ✅ EXISTS
   - 28 tasks with full details
   - Task_ID, Owner, Status, Dates, Progress
   - **Status:** Ready to use

3. **`/data_ingest/Issue_Log.csv`** ✅ EXISTS
   - 5 issues (F001-F005)
   - Severity, Status, Owner, Dates
   - **Status:** Ready to use

4. **`/data_ingest/sync_summary.json`** ✅ EXISTS
   - 5 sync operations
   - Task updates, issue updates
   - Progress metrics
   - **Status:** Ready to use

5. **`/team_logs/`** ✅ EXISTS
   - Manager: 10 log files (Louis)
   - Engineer: 7 log files (Emily)
   - Validator: 8 log files (Nick)
   - **Status:** Ready to use (needs markdown parsing)

6. **`/knowledge/reports/`** ✅ EXISTS
   - `mvr_ChatEval_20251213.md` - Complete MVR
   - `slides_ChatEval_20251213.md` - Presentation slides
   - `dcr_analysis_20251215_002608.json` - DeepCodeReviewer analysis
   - `diagrams/` - Workflow diagrams (3 files)
   - **Status:** Ready to use

7. **`/knowledge/project/2308.07201v1.pdf`** ✅ EXISTS
   - Research paper (design doc)
   - **Status:** Available (may need PDF parsing for display)

### ❌ Missing Data Files

1. **`/knowledge/project/validation_plan.md`** ❌ MISSING
   - Should contain human-readable validation plan
   - **Impact:** Medium - Can be generated from context_ledger.json
   - **Action:** Generate from context_ledger.json or create placeholder

2. **`/knowledge/reports/system_map.json`** ❌ MISSING
   - Should contain system architecture map
   - **Note:** We have `dcr_analysis_20251215_002608.json` which might contain similar data
   - **Impact:** Medium - Can use DCR analysis or generate from it
   - **Action:** Transform DCR analysis to system_map format OR use DCR analysis directly

---

## Page-by-Page Data Requirements

### 1. Dashboard (`app/page.tsx`)

**Current State:** Hardcoded data (Customer Service AI, 87% coverage, 3 issues, etc.)

**Needs:**
- Project name: "ChatEval Validation Project" ✅ (from context_ledger.json)
- Project status: "Complete" ✅ (from context_ledger.json)
- Phase: "Testing" / "Complete" ✅ (from context_ledger.json)
- Validation Coverage: Calculate from tasks ✅ (from Master_Schedule.csv)
- Last Eval Pass Rate: Calculate from test results ✅ (from context_ledger.json validation_plan.tests)
- Open Issues: Count from Issue_Log.csv ✅ (5 issues, 3 open)
- Days until milestone: Calculate from dates ✅ (from context_ledger.json)
- Recent Activity: From team_logs ✅ (parse markdown logs)
- Active Issues: From Issue_Log.csv ✅ (3 open issues)
- Team Workload: Calculate from tasks ✅ (from Master_Schedule.csv)

**Data Sources:**
- `context_ledger.json` → project_metadata, validation_status
- `Master_Schedule.csv` → task completion stats
- `Issue_Log.csv` → open issues count
- `team_logs/` → recent activity feed
- `sync_summary.json` → latest metrics

**Status:** ✅ All data available, needs API + hooks

---

### 2. Issues Page (`app/issues/page.tsx`)

**Current State:** Hardcoded issues (#VAL-142, #VAL-138, #VAL-135)

**Needs:**
- Issue list: All issues from Issue_Log.csv ✅
- Issue details: Full issue information ✅
- Severity badges: From Issue_Log.csv ✅
- Status filters: Open/Closed ✅
- Owner information: From Issue_Log.csv ✅
- Remediation playbooks: Can be generated from issue category ✅

**Data Sources:**
- `Issue_Log.csv` → All issue data
- `context_ledger.json` → Issue references in findings

**Status:** ✅ All data available, needs API + hooks

---

### 3. Tasks Page (`app/tasks/page.tsx`)

**Current State:** Hardcoded kanban board (To Do: 3, In Progress: 2, Done: 4)

**Needs:**
- Task list: All 28 tasks from Master_Schedule.csv ✅
- Task status: pending/in_progress/completed ✅
- Task owner: From Master_Schedule.csv ✅
- Task categories: From Master_Schedule.csv ✅
- Task dates: Start, Target, Completed ✅
- Task progress: Progress_Percent ✅
- Dependencies: From Master_Schedule.csv ✅

**Data Sources:**
- `Master_Schedule.csv` → All task data
- `context_ledger.json` → Task references in validation_plan.tests

**Status:** ✅ All data available, needs API + hooks

---

### 4. Reports Page (`app/reports/page.tsx`)

**Current State:** Hardcoded report cards

**Needs:**
- Report list: From knowledge/reports/ ✅
- Report metadata: Name, date, type, status ✅
- Report content: MVR, slides content ✅
- Report status: Draft/Finalized ✅

**Data Sources:**
- `knowledge/reports/mvr_ChatEval_20251213.md` → MVR report
- `knowledge/reports/slides_ChatEval_20251213.md` → Slides
- `knowledge/reports/dcr_analysis_20251215_002608.json` → DCR report
- `context_ledger.json` → Report status/approval info

**Status:** ✅ All data available, needs API + hooks

---

### 5. Graph Page (`app/graph/page.tsx`)

**Current State:** Hardcoded graph nodes (API Gateway, Intent Classifier, Router, etc.)

**Needs:**
- Graph nodes: From system architecture ✅ (can use DCR analysis)
- Graph edges: Workflow connections ✅ (from DCR analysis workflows)
- Node metadata: Agent types, descriptions ✅ (from DCR analysis)
- Trace data: Sample query traces ✅ (can generate from DCR workflows)

**Data Sources:**
- `knowledge/reports/dcr_analysis_20251215_002608.json` → System architecture
- `knowledge/reports/diagrams/workflow_*.md` → Workflow diagrams
- `context_ledger.json` → System type and agent info

**Status:** ⚠️ Need to transform DCR analysis to graph format

**DCR Analysis Structure:**
- Contains: `llm_calls`, `workflows`, `framework_detection`, `security_analysis`
- Can extract: Nodes (agents, tools, LLM calls), Edges (workflow connections)

**Action:** Create transformer to convert DCR analysis to ReactFlow graph format

---

### 6. Atlas Page (`app/atlas/page.tsx`)

**Current State:** Hardcoded tabs (overview, architecture, codebase, glossary)

**Needs:**
- Project briefing: From context_ledger.json ✅
- Architecture views: From DCR analysis ✅
- Codebase map: From DCR analysis ✅
- Runbooks: Can generate from context_ledger.json ✅
- Glossary: From context_ledger.json ✅

**Data Sources:**
- `context_ledger.json` → Project metadata, description
- `knowledge/reports/dcr_analysis_20251215_002608.json` → Architecture
- `knowledge/project/2308.07201v1.pdf` → Design doc (reference)
- `knowledge/reports/diagrams/` → Workflow diagrams

**Status:** ✅ All data available, needs API + hooks

---

### 7. Evals Page (`app/evals/page.tsx`)

**Current State:** Hardcoded metrics (94.2% accuracy, 1.8% hallucination, etc.)

**Needs:**
- Eval metrics: From test results ✅ (from context_ledger.json validation_plan.tests)
- Eval runs: Test execution history ✅ (from sync_summary.json)
- Pass rates: From test results ✅ (from context_ledger.json)
- Trend charts: Time series data ✅ (from sync_summary.json)
- Run history: From sync operations ✅

**Data Sources:**
- `context_ledger.json` → validation_plan.tests (pass rates, test results)
- `sync_summary.json` → Task updates with pass_rate metrics
- `Master_Schedule.csv` → Test task completion dates

**Status:** ✅ All data available, needs API + hooks + chart library

---

### 8. Knowledge Page (`app/knowledge/page.tsx`)

**Current State:** Hardcoded categories and documents

**Needs:**
- Document list: From knowledge/ folder ✅
- Document metadata: Name, author, updated date ✅
- Document categories: Standard/Project/Reports ✅
- Document content: Markdown/PDF content ✅

**Data Sources:**
- `knowledge/standard/` → Standard docs (if any)
- `knowledge/project/` → Project docs (2308.07201v1.pdf)
- `knowledge/reports/` → Generated reports
- `team_logs/` → Daily logs (can be treated as docs)

**Status:** ✅ All data available, needs API + hooks + document viewer

---

### 9. Workflows Page (`app/workflows/page.tsx`)

**Current State:** Hardcoded workflow cards (Smoke Test, Guardrail Validation, etc.)

**Needs:**
- Workflow definitions: Can generate from validation plan ✅
- Workflow status: Running/Ready ✅ (can infer from context)
- Workflow history: Execution history ✅ (from sync_summary.json)
- Workflow metadata: Duration, cost estimates ✅

**Data Sources:**
- `context_ledger.json` → validation_plan.tests (workflow definitions)
- `sync_summary.json` → Workflow execution history
- `knowledge/reports/diagrams/workflow_*.md` → Workflow diagrams

**Status:** ✅ All data available, needs API + hooks + workflow definitions

---

### 10. Delegation Page (`app/delegation/page.tsx`)

**Current State:** Hardcoded team members (Alex Kim, Lisa Park, Mike Johnson)

**Needs:**
- Team members: From context_ledger.json ✅ (Louis, Nick, Emily)
- Skills: From context_ledger.json ✅
- Workload: Calculate from tasks ✅ (from Master_Schedule.csv)
- Current tasks: From Master_Schedule.csv ✅
- Capacity: Calculate from task assignments ✅

**Data Sources:**
- `context_ledger.json` → team_members (names, roles, skills)
- `Master_Schedule.csv` → Task assignments per owner
- Calculate workload from task counts per person

**Status:** ✅ All data available, needs API + hooks + workload calculation

---

## Missing Infrastructure

### Critical (Must Have)

1. **API Routes** ❌
   - `/api/project` - Load context_ledger.json
   - `/api/tasks` - Load Master_Schedule.csv
   - `/api/issues` - Load Issue_Log.csv
   - `/api/activity` - Load team_logs
   - `/api/reports` - Load knowledge/reports
   - `/api/graph` - Transform DCR analysis to graph format
   - `/api/evals` - Aggregate eval metrics
   - `/api/team` - Team member data

2. **Data Loading Hooks** ❌
   - `useProjectData()` - Project context
   - `useTasks()` - Tasks data
   - `useIssues()` - Issues data
   - `useActivity()` - Activity feed
   - `useReports()` - Reports list
   - `useGraphData()` - Graph nodes/edges
   - `useEvalMetrics()` - Eval metrics
   - `useTeamMembers()` - Team data

3. **TypeScript Types** ❌
   - Project types
   - Task types
   - Issue types
   - Report types
   - Graph types
   - Team types

4. **Data Transformers** ❌
   - CSV parser for Master_Schedule.csv and Issue_Log.csv
   - Markdown parser for team_logs
   - DCR analysis → Graph format transformer
   - Activity feed aggregator

### Important (Should Have)

5. **Path Resolution** ⚠️
   - Notebook is in `/notebook/frontend/ui_2_modern_prd_techstack/`
   - Data is in `/data_ingest/`, `/knowledge/`, `.agent_core/` (relative to project root)
   - Need to resolve paths correctly in API routes

6. **Error Handling** ❌
   - Handle missing files gracefully
   - Show loading states
   - Display error messages

7. **Data Caching** ⚠️
   - Cache API responses
   - Avoid re-fetching on every render

### Nice to Have

8. **Real-time Updates** ⚠️
   - Poll for data changes
   - Or use SSE for live updates

9. **Data Validation** ⚠️
   - Validate data structure
   - Type checking

---

## Implementation Priority

### Phase 1: Core Data Loading (Week 1)
1. ✅ Create TypeScript types for all data structures
2. ✅ Create API routes for existing data sources
3. ✅ Create data loading hooks
4. ✅ Update Dashboard page to use real data
5. ✅ Update Issues page to use real data
6. ✅ Update Tasks page to use real data

### Phase 2: Advanced Pages (Week 2)
7. ✅ Update Reports page to use real data
8. ✅ Transform DCR analysis to graph format
9. ✅ Update Graph page to use real data
10. ✅ Update Atlas page to use real data
11. ✅ Update Evals page to use real data

### Phase 3: Remaining Pages (Week 3)
12. ✅ Update Knowledge page to use real data
13. ✅ Update Workflows page to use real data
14. ✅ Update Delegation page to use real data
15. ✅ Generate missing validation_plan.md (optional)

### Phase 4: Polish (Week 4)
16. ✅ Add error handling
17. ✅ Add loading states
18. ✅ Add data caching
19. ✅ Optimize performance

---

## Data Mapping Summary

| Page | Primary Data Source | Secondary Sources | Status |
|------|-------------------|-------------------|--------|
| Dashboard | context_ledger.json | Master_Schedule.csv, Issue_Log.csv, team_logs, sync_summary.json | ✅ Ready |
| Issues | Issue_Log.csv | context_ledger.json | ✅ Ready |
| Tasks | Master_Schedule.csv | context_ledger.json | ✅ Ready |
| Reports | knowledge/reports/ | context_ledger.json | ✅ Ready |
| Graph | dcr_analysis_20251215_002608.json | diagrams/ | ⚠️ Needs transformer |
| Atlas | context_ledger.json | dcr_analysis, diagrams, PDF | ✅ Ready |
| Evals | context_ledger.json (tests) | sync_summary.json | ✅ Ready |
| Knowledge | knowledge/ folder | team_logs | ✅ Ready |
| Workflows | context_ledger.json | sync_summary.json, diagrams | ✅ Ready |
| Delegation | context_ledger.json | Master_Schedule.csv | ✅ Ready |

---

## Next Steps

1. **Create data loading infrastructure** (API routes + hooks)
2. **Update all pages** to use real data instead of hardcoded
3. **Transform DCR analysis** to graph format for Graph page
4. **Test with ChatEval project** data
5. **Then add Generative UI** progressively to each page

**Estimated Time:** 2-3 weeks for full data integration, then ready for Generative UI features.

