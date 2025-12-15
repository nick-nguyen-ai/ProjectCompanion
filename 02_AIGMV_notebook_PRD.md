
# AIGMV Notebook – Product Requirements Document (PRD)

**Version:** v0.1  
**Owner:** AIGMV – AI & General Model Validation  
**Document type:** Product Requirements Document  
**Last updated:** TBD

---

## 1. Overview

### 1.1 Product summary

AIGMV Notebook is a web-based application that provides a unified, role-aware workspace for managing AI / agentic model validation projects within the AIGMV Agentic Validation Platform.

It sits on top of shared capabilities such as:

- **ProjectCompanion** (project context, validation templates, governance rules)
- **Validation SDK / Evals engine** (guardrail tests, RAG evals, regression suites)
- **Agentic orchestration frameworks** (e.g. LangChain, LangGraph, DeepAgent)
- **Observability layer** (traces, logs, metrics)

The Notebook is primarily a **frontend shell** and orchestration layer. It does *not* implement core validation logic itself. Instead, it:

- Surfaces project context and architecture in a coherent way  
- Orchestrates validation workflows using backend services  
- Generates and manages reports and evidence  
- Provides a consistent UI for PMs, validators, engineers, new joiners, and auditors

### 1.2 Problem statement

Current validation projects suffer from:

- Fragmented artefacts (PRDs, policies, code, eval results, decisions spread across tools)
- Manual reporting and status tracking
- Poor visibility into complex agentic workflows and where to place validation hooks
- Slow onboarding for new joiners who must reconstruct system understanding from scratch

AIGMV Notebook centralises **context, status, workflows, and reporting** in one interface, integrated with the underlying agentic validation platform.

### 1.3 Goals

1. Provide a **single pane of truth** for each validation project (context, architecture, status, evidence).
2. Reduce manual effort for **status reporting, validation summarisation, and stakeholder updates**.
3. Simplify **onboarding** for new team members by providing a live, accurate view of the system and workflows.
4. Improve **governance and auditability** by grounding reports and decisions in traceable evidence.
5. Enable **consistent integration** with multi-agent orchestration frameworks and validation hooks.

### 1.4 Non-goals

- Implementing core validation algorithms / eval logic (this belongs in the SDK and backend services).
- Handling source control operations (e.g. Git workflows) beyond linking to relevant repositories.
- Replacing specialised observability tools; the Notebook will consume their outputs, not replicate them.
- Acting as a general-purpose IDE; code editing will be limited to configuration-style interactions (e.g. prompts, YAML, metadata) where needed.

---

## 2. Users & Personas

### 2.1 Primary personas

1. **Project Manager / Project Lead**
   - Owns delivery timelines and communication.
   - Needs project status, risks, validation coverage, and reports.

2. **Model Validator / Risk Analyst**
   - Designs and executes validation plans and eval suites.
   - Needs visibility into agent flows, hooks, eval results, and issues.

3. **Engineer / Model Developer**
   - Implements models, tools, and agentic workflows.
   - Needs system architecture views, codebase mapping, traces, and operational runbooks.

4. **New Joiner (any role)**
   - Requires fast onboarding into project context and architecture.

5. **Audit / Risk Stakeholder (read-only)**
   - Needs traceable evidence, historical decisions, and validation summaries.

### 2.2 Key use cases

- Quickly answer “Where are we up to and what changed since last week?”  
- See a high-level map of the agentic application and walk through an example trace.  
- Generate a validation report / technical report / project update, then refine specific sections.  
- Run or re-run validation workflows (guardrail evals, regression tests, readiness checks).  
- Explore documentation, policies, and prior decisions through unified search with citations.  
- Onboard a new validator or engineer without needing several hours of manual handover.

---

## 3. Success Metrics

Initial qualitative and quantitative success criteria:

- **Adoption**
  - ≥ 80% of active validation projects use AIGMV Notebook as their primary coordination surface.
- **Reporting efficiency**
  - ≥ 50% reduction in time required to prepare standard status / validation reports.
- **Onboarding time**
  - ≥ 30% reduction in time for a new joiner to become productive on a project.
- **Governance**
  - All validation signoffs traceable to concrete evidence (eval runs, artefacts, decisions) within the Notebook.
- **User satisfaction**
  - PMs and validators report improved clarity and reduced context-switching in internal surveys.

---

## 4. Scope

### 4.1 In scope (v1–v2)

- Web application with role-aware navigation and modules.
- Tight integration with the AIGMV validation backend and observability layer.
- Support for the ten core feature areas (see Section 5).
- Ability to support multiple concurrent projects with separate contexts.

### 4.2 Out of scope (for now)

- Multi-tenant external-facing version for third parties.
- Fine-grained visual customisation by end users.
- Offline mode.

---

## 5. Functional Requirements (Top 10 Features)

The following are the ten core feature areas, with emphasis on four “hero” features for early demo (P0) and six that can be front-end first / backend later (P1).

Legend:  
- **Priority P0** – Must have in first usable version / demo.  
- **Priority P1** – Important, can have stubbed backend initially.

### 5.1 Home / Project Cockpit (P0)

**Description**  
A landing view providing project status, health, key metrics, and quick access to core actions.

**Requirements**

- Display high-level project information:
  - Project name, owner, current phase, key dates.
  - RAG status (overall, by stream if applicable).
  - Short list of top risks / issues.
  - “What changed since last update” (e.g. new eval runs, new decisions, updated reports).
- Provide primary actions as prominent buttons (configurable per role), e.g.:
  - “Generate report”
  - “View agent graph”
  - “Trace a query”
  - “Run readiness checks”
- Show a “Recent activity” feed:
  - Last reports generated.
  - Last eval runs.
  - Recent key decisions.
- Support filtering by project (if user has access to multiple projects).

---

### 5.2 Project Atlas (Context, Architecture, Onboarding) (P0)

**Description**  
A “Project Atlas” section that aggregates core context, architecture documentation, and onboarding paths.

**Requirements**

- **Project briefing:**
  - Goal, scope, non-goals.
  - Target users and stakeholders.
  - High-level success metrics and constraints.
- **Agentic workflow description:**
  - Textual explanation of main flows (happy path + key variants).
  - Role of each agent and tools involved.
- **Architecture views:**
  - High-level system diagram (frontends, services, LLMs, data stores, observability).
  - Agent graph overview (links into the Agent Graph module).
- **Codebase map:**
  - High-level repository layout (modules/packages).
  - Key entry points (APIs, workers, pipelines).
  - Links to external code repos (read-only).
- **Runbooks & operations:**
  - How to run locally / in non-prod.
  - How to trigger standard eval suites.
  - How to interpret basic metrics and dashboards.
- **Glossary & decisions:**
  - A curated glossary for project-specific terms.
  - Summary of key decisions with links into the Governance / evidence.

Atlas content should be a combination of curated human-written text and live-linked artefacts (e.g. auto-generated diagrams, lists from repos, links to traces).

---

### 5.3 Report Studio (Generate, Review, Revise) (P0)

**Description**  
Workspace to generate and iteratively refine project reports (validation reports, technical deep dives, project updates, executive readouts).

**Requirements**

- **Templates:**
  - Support multiple report types (e.g. Validation Summary, Technical Deep Dive, Weekly Status, Release Readiness Memo).
  - Each template defines structure (sections, subsections) and required content areas.
- **Generation:**
  - Allow user to select:
    - Project.
    - Report type.
    - Time window or version scope (e.g. “changes since last release”).
  - Call backend / LLM to generate an initial draft using project context and eval results.
- **Editor:**
  - Render report as an editable document within the UI.
  - Allow section-level operations:
    - Regenerate section.
    - Shorten / expand.
    - Change tone (technical / executive).
    - Add or strengthen evidence (with citations).
  - Support **highlighted-span editing**:
    - User highlights a paragraph or sentence and issues a natural-language edit request.
- **Versioning:**
  - Store multiple report drafts with:
    - Timestamp.
    - Author.
    - Underlying data snapshot / context hash if available.
  - Show diff between versions at section level.
- **Evidence & citations:**
  - Every factual claim should be backed by links to:
    - Artefacts (docs, tickets).
    - Eval runs.
    - Traces or logs.
  - Allow user to view the evidence inline or via side panel.
- **Export:**
  - Export to PDF / DOCX / Markdown.
  - Copy link to report within Notebook (for internal sharing).

---

### 5.4 Agent Graph Visualiser & Trace-a-Query (P0)

**Description**  
Interactive visualisation of the agentic workflow (e.g. LangGraph / DeepAgent), plus the ability to replay or inspect the path of a real query.

**Requirements**

- **Graph visualisation:**
  - Display nodes representing agents, tools, and external services.
  - Display edges representing control flow / message passing.
  - Show node metadata on click:
    - Type (agent / tool / router).
    - Responsibilities and description.
    - Owner (person / team).
    - Linked prompts / configs.
- **Hook planning:**
  - Allow visual annotation of nodes / edges where validation hooks should attach.
  - Indicate which hooks currently exist (from backend configs) vs planned.
  - Highlight coverage gaps (e.g. “no safety eval between X and Y”).
- **Trace-a-query:**
  - Let user:
    - Select a sample query from recent traffic, or
    - Enter a query and trigger a run in a non-prod environment.
  - Display:
    - The exact path taken through the graph.
    - Inputs / outputs at each step (redacted as required).
    - Any validation checks that ran and their results.
- **Integration with observability:**
  - Fetch trace data from the observability backend (e.g. tracing service).
  - Link from a trace step back to logs / metrics where possible.

---

### 5.5 Knowledge Hub – Unified Q&A over Artefacts (P1)

**Description**  
NotebookLM-style knowledge workspace to search, browse, and query project artefacts with citations.

**Requirements**

- Index relevant artefacts:
  - PRDs, design docs, validation plans.
  - Model documentation.
  - Policies and standards.
  - Meeting notes and decisions.
  - Eval run summaries.
- Provide:
  - Semantic search with filters (by type, date, owner).
  - Q&A with concise answers and **mandatory citations**.
  - “Explain this doc” and “Summarise for role X” features.
- Allow users to pin key artefacts or curated “reading packs” for a given role or phase.

Initial implementation may use a subset of sources; extensibility is critical.

---

### 5.6 Workflow Runner – One-click Orchestration (P1)

**Description**  
Control panel for triggering backend workflows related to validation and reporting.

**Requirements**

- Present pre-configured workflows (backed by backend APIs), such as:
  - Run guardrail eval suite.
  - Run RAG eval suite.
  - Run regression tests on scenario X.
  - Generate daily/weekly project status summary.
  - Run release readiness checklist.
- For each workflow:
  - Show a short description and expected runtime / impact.
  - Allow selection of key parameters (environment, dataset, config version).
  - Show execution status (queued, running, succeeded, failed).
  - Link to run outputs (reports, metrics, logs).
- Provide a history view of previous executions with filters and basic analytics (e.g. pass/fail counts over time).

---

### 5.7 Tasks & Delivery (Task Mining & Dependencies) (P1)

**Description**  
View for managing tasks derived from validation plans, reports, and meetings, focusing on coverage and dependencies rather than replacing existing ticketing tools.

**Requirements**

- List tasks with:
  - Title, description.
  - Owner.
  - Status and due date.
  - Link to originating artefact (e.g. a finding, a plan, a report).
- Dependency view:
  - Indicate which tasks block others.
  - Surface critical path items.
- Basic task creation:
  - Manually by users.
  - Auto-suggested from structured sources (e.g. known findings, plan items).
- Integration:
  - Optional linking to external ticketing systems (e.g. JIRA) for ID and status synchronisation (out-of-scope for v1 but design should accommodate).

---

### 5.8 Skill-based Delegation & Workload Balancing (P1)

**Description**  
Suggests task owners based on skill profiles and workload, helping PMs distribute work more fairly and effectively.

**Requirements**

- Maintain a simple user skill and capacity profile, e.g.:
  - Skills (e.g. “RAG evals”, “guardrail tuning”, “infra”, “reporting”).
  - Role and seniority.
  - Current load (number of active tasks or estimated hours).
- For a given task:
  - Recommend owners and show justification (e.g. skills match + current load).
- Provide overview of workload distribution across the team for a project.
- Start with read-only recommendations; final assignment remains a human decision.

---

### 5.9 Eval Dashboard – Regression & Drift (P1)

**Description**  
Dashboard to track evaluation results over time, compare runs, and detect regressions or drift.

**Requirements**

- Display:
  - Key metrics for each eval suite (e.g. accuracy, F1, refusal rate, safety scores).
  - Time series of metrics across runs.
  - Environment / model version / configuration labels.
- Comparisons:
  - Compare two runs side-by-side.
  - Highlight significant changes (metric deltas beyond thresholds).
- Slicing:
  - Support slicing by scenario, intent type, or risk tier (subject to data availability).
- Integration:
  - Link runs to Workflow Runner and to reports where these results are used.

---

### 5.10 Issues & Remediation Playbooks (P1)

**Description**  
Workspace for managing issues / findings raised by validation and mapping them to remediation plans.

**Requirements**

- Issues:
  - Each issue includes description, severity, category, owner, status.
  - Linked evidence (failed evals, traces, artefacts).
- Suggested remediation:
  - Allow human-curated remediation steps and acceptance criteria.
  - Optionally suggest remediation patterns (e.g. “adjust retrieval filter”, “tighten prompt guardrails”) provided by the backend.
- Status:
  - Track open, in-progress, resolved, and verified states.
- Reporting:
  - Provide a roll-up of issues by severity, category, and status for use in reports.

---

## 6. UX / UI Design

### 6.1 Overall principles

- **Role-aware**: content and primary actions adapt to user role (PM, validator, engineer, new joiner).
- **Consistent layout**: each module uses a predictable pattern (overview, controls, main view, metadata).
- **Traceable by design**: always provide a clear link from UI components (claims, charts, nodes) back to underlying evidence.
- **Lightweight interactions**: rely on side panels, modals, and tabs instead of deep navigation trees where possible.

### 6.2 Information architecture

- **Global navigation (left sidebar):**
  - Home
  - Project Atlas
  - Agent Graph & Trace
  - Report Studio
  - Knowledge Hub
  - Workflow Runner
  - Tasks & Delivery
  - Evals Dashboard
  - Issues & Playbooks
  - (Optionally) Governance / Activity Log

- **Top bar:**
  - Project selector.
  - Role selector (or inferred from identity).
  - User profile & settings.

### 6.3 Home / Project Cockpit UX

- Hero area:
  - Project title, phase, overall RAG, brief description.
- Cards:
  - Status summary (key milestones, completion %).
  - Risks & issues (top 3).
  - Latest eval results snapshot.
  - Recent activity feed.
- Action buttons:
  - “Generate report”
  - “View agent graph”
  - “Trace a query”
  - “Run readiness check”

### 6.4 Project Atlas UX

- Tabbed layout:
  - Overview (goal, scope, non-goals).
  - Architecture (system diagram, agentic overview).
  - Codebase (repository map, entry points).
  - Runbooks (operations, troubleshooting).
  - Glossary & decisions.
- Diagrams rendered as interactive components (hover to see details, click to jump to relevant module).

### 6.5 Agent Graph & Trace UX

- Graph canvas with:
  - Zoom and pan.
  - Node types visually distinguished (agent, tool, external).
  - Color / icon for nodes with validation hooks.
- Right-hand side panel:
  - Node details on selection.
  - List of applied hooks and their status.
- Trace mode:
  - When a query run is selected, highlight the exact path.
  - Show step-by-step log as a timeline beneath or beside the graph.

### 6.6 Report Studio UX

- Left panel:
  - Report type and metadata (project, date range, target audience).
  - Section outline (collapsible tree).
- Center:
  - Rich text editor with:
    - Inline evidence tags.
    - AI action menu on selection (revise, shorten, rephrase, add evidence).
- Right panel:
  - Evidence / source viewer.
  - Version history and diffs.

### 6.7 Knowledge Hub UX

- Simple two-pane layout:
  - Left: search input and filters (doc type, date range, source).
  - Right: results list and detailed view.
- Q&A mode:
  - Chat-like interface on top, with documents and citations shown underneath.

### 6.8 Workflow Runner UX

- List of available workflows as cards:
  - Name, description, typical use case.
- For selected workflow:
  - Parameter form.
  - Execution history table.
  - Status indicators and links to outputs.

### 6.9 Tasks & Delivery / Delegation UX

- Table view of tasks with:
  - Owner, status, due date, source.
- Optional workload view:
  - Bar chart or list of tasks by owner.
- Assignment helper:
  - On selecting a task, show recommended owners and rationale.

### 6.10 Evals Dashboard UX

- Dashboard layout:
  - Metrics summary (cards).
  - Time series chart for selected metrics.
  - Run table with filters (date, environment, suite).
- Comparison mode:
  - Select two runs to compare metrics and highlight deltas.

### 6.11 Issues & Playbooks UX

- Issues list:
  - Severity, status, owner, linked artefacts.
- Detail view:
  - Full description, remediation plan, and acceptance criteria.
  - Links to related eval runs and reports.

---

## 7. Technical Architecture & Stack

### 7.1 Frontend

- **Framework:** Next.js (latest LTS) for hybrid SSR/CSR and routing.
- **Language:** TypeScript for static typing and safety.
- **UI Library:** Material UI (MUI) v6 as the primary component library.
- **Styling:**
  - MUI theme customisation for branding.
  - CSS-in-JS via MUI’s preferred styling solution (emotion or styled-components, depending on v6 defaults).
- **State management:**
  - React Query (TanStack Query) for server state.
  - Lightweight client state solution (e.g. Zustand or Context + reducers) for UI-level state.
- **Form & validation:**
  - React Hook Form or similar for complex forms (workflow parameters, report metadata).
- **Visualisation:**
  - Graph visualisation library (e.g. React Flow) for agent graph.
  - Charting library (e.g. Recharts or similar) for dashboards.

### 7.2 Backend

*(Assumptions – detailed backend design may live in a separate document.)*

- **Runtime:** Node.js (LTS) for API services.
- **API style:** REST or GraphQL for the Notebook frontend integration.
- **Services:**
  - Project service (projects, metadata, roles).
  - Artefact service (links to docs, policies, files).
  - Evals service (triggering workflows, storing results).
  - Reports service (templates, drafts, versions).
  - Graph / orchestration service (agent graph, traces).
  - Identity / access integration (with internal SSO / IAM).
- **Integration with agentic frameworks:**
  - Backend services interact with LangChain / LangGraph / DeepAgent-based apps via:
    - HTTP APIs.
    - Orchestration config endpoints.
    - Logging / tracing hooks.
- **Observability:**
  - Integration with existing tracing and logging platforms.
  - Structured logs for all Notebook actions that affect governance (e.g. approvals, report finalisation).

### 7.3 Data storage

- **Relational DB** (e.g. PostgreSQL) for:
  - Projects, users, roles.
  - Reports and drafts metadata.
  - Task metadata.
  - Issues and decisions.
- **Object storage** for:
  - Generated report documents (PDF, DOCX).
  - Exported artefacts.
- **Search / vector store** (backed by separate infra) for Knowledge Hub.

---

## 8. Data Model (High-level)

Key entities (simplified):

- `Project`
  - id, name, description, phase, owner, created_at, updated_at
- `User`
  - id, name, email, role(s), skill_profile
- `Artefact`
  - id, project_id, type, title, source (URL / path), created_at
- `EvalRun`
  - id, project_id, suite_name, config_ref, environment, started_at, finished_at, status, metrics (JSON)
- `Report`
  - id, project_id, type, status (draft/final), created_by, created_at
- `ReportVersion`
  - id, report_id, version_number, content, metadata_snapshot, created_at
- `Task`
  - id, project_id, title, description, status, owner_id, due_date, source_ref
- `Issue`
  - id, project_id, severity, category, description, status, owner_id
- `Decision`
  - id, project_id, description, decided_by, decided_at, evidence_refs (JSON)
- `AgentNode`
  - id, project_id, type, name, description, config_ref, owner_id
- `Trace`
  - id, project_id, query, graph_path, steps (JSON), created_at

Exact schemas will be refined during implementation.

---

## 9. Non-functional Requirements

### 9.1 Security & access control

- Integrate with internal identity provider (SSO).
- Role-based access control:
  - Per-project permissions (view / edit / administer).
  - Role-based feature access (e.g. only validators can approve certain actions).
- Ensure that sensitive content and eval data respect data classification standards.

### 9.2 Auditability & governance

- Log all key actions:
  - Report finalisation.
  - Issue status changes.
  - Execution of workflows.
  - Changes to project configuration.
- Provide exportable logs for audit when required.

### 9.3 Performance

- Reasonable response times for typical interactions:
  - < 300ms for standard UI queries (status, lists).
  - Long-running workflows handled asynchronously with status polling.
- Graph rendering should remain usable up to moderately complex graphs (tens to low hundreds of nodes).

### 9.4 Reliability

- The Notebook should degrade gracefully if backend services are partially unavailable:
  - Display stale data with clear timestamps.
  - Disable actions that cannot be performed safely.

### 9.5 Extensibility

- Design API and UI modules so that:
  - New report templates can be added without core rewrites.
  - New workflows can be added to Workflow Runner via configuration.
  - New visualisations can be introduced into dashboards with minimal changes.

---

## 10. Phasing & Roadmap (High-level)

### Phase 0 – Concept / Clickable Prototype

- Static Next.js prototype with:
  - Home / Cockpit.
  - Project Atlas skeleton.
  - Report Studio skeleton.
  - Agent Graph mock.
- Hard-coded or mocked data for demo.

### Phase 1 – Core Hero Features (P0)

- Implement functional:
  - Home / Project Cockpit (live project and activity data).
  - Project Atlas (live links to artefacts, basic diagrams).
  - Report Studio (end-to-end: generate, edit, version, export).
  - Agent Graph & Trace (integrated with real graph config and traces).
- Basic integration with backend services and tracing.

### Phase 2 – Operational Features (P1 Frontend + Backend)

- Knowledge Hub (initial set of artefacts, basic Q&A).
- Workflow Runner (primary validation workflows).
- Tasks & Delivery (simple task list and dependencies).
- Eval Dashboard (core metrics and run history).
- Issues & Playbooks (issue management and linking to evidence).

### Phase 3 – Optimisation & Intelligence

- Skill-based delegation recommendations.
- Advanced slicing / drift detection in Evals.
- Smarter remediation suggestions in Playbooks.
- Richer onboarding experiences (guided tours, per-role starting points).

---

## 11. Open Questions

- Which specific internal systems will be used for:
  - Identity and access management?
  - Artefact storage and linking (Confluence, SharePoint, etc.)?
  - Tracing / logging?
- What model(s) and infra will power:
  - Report generation and revision?
  - Knowledge Hub Q&A?
- How tightly coupled should Notebook be to a specific orchestration framework (LangGraph vs others), or should a generic abstraction be defined?
- Which export formats are mandatory for reports for compliance (e.g. internal MVR templates)?

These will be refined with architecture and platform teams during detailed design.

---
