
# Product Requirements Document (Master)
## AIGMV Agentic Validation Platform

**Version:** 0.2  
**Status:** Draft for Review  
**Owner:** AIGMV (AI & General Model Validation)  
**Audience:** General Manager, MRM Leadership, Architecture, Engineering Leads  
**Date:** December 2025  

---

## 1. Executive Summary

### 1.1 Vision

As GenAI adoption accelerates across the bank, the **Model Risk Management (MRM)** function is facing rapidly growing demand to validate:

- Chatbots and conversational agents,  
- RAG (Retrieval-Augmented Generation) systems,  
- Multi-agent / tool-using workflows,  
- Guardrail and safety layers.

The current validation approach is **manual, fragmented, and reactive**. Each project is set up from scratch; codebases are reverse-engineered by hand; documentation is written as a post-mortem; and key decisions live in email threads and spreadsheets.

The **AIGMV Agentic Validation Platform** aims to change this by delivering a **standardized, agentic framework** that:

- **Standardizes** how GenAI validations are structured, documented, and governed.  
- **Automates** repetitive analysis, evaluation, and reporting work using LLM agents.  
- **Delegates** the right tasks to the right people at the right time through intelligent tasking and a high-level UI.  
- **Extends** day‑to‑day productivity through focused GenAI tools that support (but do not fragment) the validation workflow.

This master PRD defines the platform vision and describes four core components:

1. **AIGMV ProjectCompanion** – the standard validation project “OS” (repo + CLI + agent core).  
2. **AIGMV SDK** – a shared library of GenAI validation methods and APIs.  
3. **AIGMV Notebook** – a multi-agent, NotebookLM-style UI for high-level management and collaboration.  
4. **AIGMV GenAI Suite** – a set of productivity applications (email writers, paper/policy readers, content generators, etc.) that plug into the same context and support continuous workflow improvement by the whole team.

Each of these will have its own detailed PRD. This document explains how they fit together to form a coherent platform.

---

## 2. Motivation & Problem Statement

### 2.1 Current Pain Points in GenAI Validation

Across recent GenAI validation engagements, several recurring bottlenecks systematically slow down delivery and increase risk.

#### Bottleneck 1: Codebase Comprehension & Agentic Workflow Extraction

- Validators currently **reverse-engineer agentic workflows by hand**:
  - Manual code inspection to identify LangChain/LangGraph/custom orchestration layers.
  - Tracing how prompts, tools, and RAG components are wired together.
  - Ad-hoc scripts or notebooks to exercise entry points and infer behaviour.
- There is **no standard way** to extract a normalized “system map” of the GenAI/agent workflow.
- Large codebases contain significant engineering noise that obscures the actual flows that need validation.

**Impact:** Days or weeks lost simply figuring out *what* needs to be validated before any real testing starts.

---

#### Bottleneck 2: Knowledge Transfer & Onboarding

When a new validator joins mid-stream, they struggle to find and understand:

- **Business context**: what the GenAI system does, what decisions it influences, and why the validation matters.
- **Technical rationale**: why this architecture and guardrail design were chosen, which risks were accepted or rejected.
- **Test history**: what has already been tested, what issues are known vs new, which risks are still open.
- **Policy interpretation**: how generic AI/model risk policies have been concretely applied in this case.
- **Team conventions**: where artefacts live (Git vs OneDrive), which tools are standard, how work is logged.
- **Current state**: validation phase, remaining scope, deadlines, and definition of done.
- **Decision & issue history**: who decided what, when, and why.

Information is scattered across Git, OneDrive, email, Teams, and people’s heads.

**Impact:** New team members take **days or weeks** to become productive, and teams repeatedly answer the same questions.

---

#### Bottleneck 3: Task Delegation & Use of Expertise

- Senior experts are often overloaded with **low-value tasks** (formatting decks, updating trackers).
- Junior members are sometimes assigned **complex work** (policy interpretation, complex agent debugging) without enough guidance.
- Critical path items (e.g. data access checks, safety evaluations) can sit with overloaded or mis-matched owners.
- Task allocation is typically **implicit and opaque**, making bottlenecks hard to see.

**Impact:** Timelines slip, rework increases, and expertise is under-utilized.

---

#### Bottleneck 4: Documentation Overhead & Reuse

- Model Validation Reports (MVRs), slide packs, and status updates are manually assembled from:
  - Git logs, OneDrive files, emails, Teams chats, and ad-hoc notes.
- Policy mappings (which test covers which policy clause) are recreated from scratch each time.
- Previous work is hard to reuse:
  - Different folder structures, formats, and conventions.
  - No central catalog of reusable code, tools, or test patterns.

**Impact:** High documentation burden, inconsistent quality, and missed opportunities to reuse proven patterns.

---

#### Bottleneck 5: Fragmented “Side Tools”

- Individual validators often create small GenAI helpers (email writers, note summarizers, paper readers, code snippet generators) that:
  - Live in separate notebooks or chat threads,
  - Do not share context with the main validation project,
  - Are not visible or reusable across the team.
- This leads to:
  - Lost productivity opportunities,
  - Inconsistent tooling,
  - Missed chances to capture and systematize local innovations.

**Impact:** Helpful tools remain personal hacks instead of becoming part of a coherent validation platform.

---

## 3. Solution Overview: AIGMV Agentic Validation Platform

### 3.1 Platform Vision

The **AIGMV Agentic Validation Platform** is a **cohesive ecosystem** of tools and frameworks designed to:

- **Standardize** the structure, artefacts, and workflows of GenAI validation projects.
- **Automate** heavy, repetitive steps such as code comprehension, evaluation, and report drafting via LLM-powered agents.
- **Delegate** work intelligently by surfacing tasks, risks, and dependencies to the right people through an agentic UI.
- **Harness team-wide innovation** by providing a structured home for productivity GenAI tools that augment (rather than fragment) the validation workflow.

The platform is built around **three pillars**:

1. **Standardization** – Every GenAI validation project starts from the same strong baseline.  
2. **Automation** – LLM agents perform structured, repeatable tasks, not ad-hoc one-off scripts.  
3. **Delegation** – Managers get a clear, live view of status and workload; validators get guided next steps.

These pillars are realized through four core components:

- **AIGMV ProjectCompanion** – the standard project framework.  
- **AIGMV SDK** – the validation methods engine.  
- **AIGMV Notebook** – the high-level agentic workspace.  
- **AIGMV GenAI Suite** – a curated set of productivity applications that plug into the same context and support continuous improvement of the validation workflow.

---

## 4. Platform Components

### 4.1 AIGMV ProjectCompanion (Standardization Spine)

**Role:**  
ProjectCompanion is the **project management framework** and “Operating System” for each GenAI validation engagement.

**Key responsibilities:**

- Provide a **standard template repository** for every validation project, including:
  - Opinionated folder structure (code, specs, logs, knowledge base).
  - Embedded automation assets: Claude Skills, agents, prompts, hooks to call AIGMV SDK.
  - Initial knowledge assets: model risk policies, validation report guidelines, general process guidelines.
- Maintain the **context ledger** (`context_ledger.json`) as a single source of truth for:
  - Project metadata (risk tier, policy version, template version).
  - System map (RAG/agent workflows, key components).
  - Tool usage and evaluation results.
  - Document status (MVR, slides) and major decisions.
- Offer a **CLI** (`projectcompanion`) for reproducible workflows:
  - `init` – Socratic kickoff, metadata capture, initial code and documentation scan.
  - `sync` – Safe status sync from shared trackers and codebase.
  - `report` – Daily logs and summaries.
  - `generate mvr` / `generate slides` – Draft deliverables based on ledger and logs.
- Integrate with the **AIGMV SDK** for running RAG/agent/guardrail evaluations.
- Expose project state cleanly to **AIGMV Notebook** (UI) and relevant tools in the **GenAI Suite** via the context ledger and logs.

Each validation engagement has **one ProjectCompanion repo**, cloned, extended, and used by the team.

---

### 4.2 AIGMV SDK (Validation Methods Engine)

**Role:**  
AIGMV SDK is the **shared validation engine** – a software development kit that implements standardized evaluation methods for GenAI systems.

**Key responsibilities:**

- Provide core evaluation capabilities for:
  - **RAG systems** (retrieval quality, groundedness, faithfulness, answer quality).
  - **Agentic workflows** (tool-use correctness, robustness, failure modes, latency).
  - **Guardrails & safety** (policy compliance, PII, jailbreak / harmful content detection).
- Expose **Python APIs** for internal use:
  - Functions such as `evaluate_rag()`, `evaluate_agent()`, `evaluate_guardrails()`.
  - Common data schemas (inputs, outputs, metrics) to enable consistent reporting.
- Optionally expose an **internal HTTP API**:
  - Allow dev teams to run early validation checks directly from their own applications or CI without adopting the full ProjectCompanion framework.
- Integrate seamlessly with ProjectCompanion:
  - ProjectCompanion’s agents and hooks call AIGMV SDK functions at defined points in the agent graph / RAG pipeline.
  - Results are written back into `context_ledger.json` and `/team_logs` for use in reports and UI.
- Provide a stable foundation that **AIGMV Notebook** and selected **GenAI Suite** apps can call when they need standardized evaluation logic.

The SDK is versioned independently (e.g. `AIGMV SDK v0.8`) and is the **single source of truth** for evaluation logic across MRM and development teams.

---

### 4.3 AIGMV Notebook (Agentic UI Workspace)

**Role:**  
AIGMV Notebook is a **multi-agent UI application**, inspired by tools like NotebookLM, providing a one-stop interface to **view, query, and manage** validation projects.

**Key responsibilities:**

- Present a **project overview**:
  - Status, risk tier, key milestones, open issues.
  - Visual view of progress against validation plan.
- Enable **task and workload management**:
  - Surface tasks extracted from validation plans and logs.
  - Suggest owners based on skills and availability (delegation pillar).
- Provide **knowledge navigation**:
  - Summarize and search across:
    - PRD, design docs, policies,
    - Team logs, meeting notes, decisions,
    - Evaluation results from AIGMV SDK.
- Offer **action triggers**:
  - Allow managers and validators to:
    - Trigger key ProjectCompanion workflows (e.g. daily report generation, MVR updates).
    - Run or re-run selected evaluations via the SDK.
- Act as the **high-level control panel** for the validation lifecycle, while delegating heavy lifting to:
  - ProjectCompanion (project orchestration, ledger management),
  - AIGMV SDK (evaluation),
  - And optionally launching relevant tools in the **GenAI Suite** for focused tasks (e.g. drafting stakeholder emails about a new finding).

AIGMV Notebook does **not** implement its own validation logic; it is a client of ProjectCompanion and the SDK.

---

### 4.4 AIGMV GenAI Suite (Productivity & Support Applications)

**Role:**  
The AIGMV GenAI Suite is a collection of **productivity-focused GenAI tools** that support the validation process without fragmenting it. It provides a structured home for “side tools” that individual team members might otherwise build in isolation.

**Key responsibilities:**

- Deliver **lightweight, task-specific applications** that integrate with the platform’s context, such as:
  - Email and stakeholder communication writers (e.g. drafting escalation emails, status summaries).
  - Paper and policy readers (e.g. summarising academic papers, regulatory texts, internal policies for a specific project).
  - Meeting note generators and action item extractors.
  - Quick comparison and diff tools for model versions, prompts, or evaluation runs.
  - Template generators for JIRA tickets, risk register entries, or change requests.
- Ensure these tools:
  - Read from the **same context sources** as ProjectCompanion and Notebook (context ledger, knowledge base, logs).
  - Write outputs in **standard locations and formats** that can be consumed by ProjectCompanion (e.g. logs, draft sections for MVR, draft emails stored under `/team_logs`).
- Provide a **safe contribution path**:
  - Any team member can propose or develop a new GenAI helper app.
  - If approved, it is onboarded into the Suite with:
    - Clear scope,
    - Standard integration points,
    - Governance around data access.

The GenAI Suite is intentionally **flexible and extensible**: it is the place where incremental productivity ideas can live and mature, while the core platform (ProjectCompanion, SDK, Notebook) remains clean and focused.

---

## 5. Mapping the Three Pillars to Components

### 5.1 Pillar 1 – Standardization

**Goal:** Every GenAI validation engagement starts from a consistent baseline and follows a recognizable lifecycle.

**Enabled by:**

- **ProjectCompanion**
  - Standardized repo template with enforced folder structure.
  - Built-in policies, templates, and validation plans.
  - Common CLI workflows for init, sync, reporting, and deliverables.
- **AIGMV SDK**
  - Standard evaluation methods and metrics across projects.
  - Consistent data schemas for results (easier comparison and reuse).
- **AIGMV Notebook**
  - Standard project views and status dashboards across engagements.
  - Consistent way for managers to review and compare projects.
- **AIGMV GenAI Suite**
  - Standardised, governed home for productivity tools so they:
    - Use consistent inputs and outputs,
    - Do not create parallel, contextless workflows,
    - Align with the same policies and templates used by the core platform.

---

### 5.2 Pillar 2 – Automation

**Goal:** Reduce manual, repetitive work across code understanding, evaluation, reporting, status tracking, and routine communication.

**Enabled by:**

- **ProjectCompanion**
  - LLM-powered code comprehension (“agentic code reader”) to build an initial system map.
  - Automated generation of validation plans and gap analyses from design docs and policies.
  - Automated drafting of MVRs and slide decks from the context ledger and logs.
- **AIGMV SDK**
  - Reusable evaluation functions for RAG, agents, and guardrails.
  - A consistent engine that ProjectCompanion agents can call for test execution.
- **AIGMV Notebook**
  - Multi-agent workflows to summarise status, collate findings, and propose next steps.
  - UI actions that trigger automated workflows instead of manual scripting.
- **AIGMV GenAI Suite**
  - Automation of “surrounding” tasks:
    - Drafting emails, meeting notes, summaries.
    - Extracting key points from long documents.
    - Generating boilerplate content for reports and tickets.
  - Ensures high-volume but low-complexity work is offloaded from human validators.

---

### 5.3 Pillar 3 – Delegation

**Goal:** Optimize use of human expertise and ensure work is allocated to the right people at the right time.

**Enabled by:**

- **ProjectCompanion**
  - Captures structured tasks, status, and decisions in the context ledger.
  - Supports skill-based task suggestions (e.g. security tasks to security specialist).
- **AIGMV Notebook**
  - Surfaced task lists and workload views for managers.
  - Agentic suggestions for who should own what, based on task type, risk, and skills.
  - Clear visibility of bottlenecks and blockers.
- **AIGMV SDK**
  - Provides reliable, repeatable evaluation logic so humans can focus on interpretation and decision-making, not mechanics.
- **AIGMV GenAI Suite**
  - Lets individuals pull in **just enough GenAI help** for their own work (e.g. drafting a response, summarising a paper) without stepping outside the platform.
  - Encourages bottom-up innovation: team members can propose new tools that remove friction from specific steps, which are then integrated and shared.

---

## 6. High-Level Architecture & Data Flow

At a high level:

1. **ProjectCompanion**:
   - Runs locally in a standard repo for each validation engagement.
   - Reads:
     - Application code.
     - Design docs and policies.
     - Project-specific knowledge in `/knowledge_base`.
   - Writes:
     - `context_ledger.json` (project memory).
     - `/team_logs` (human and agent logs).
     - Draft specs, MVRs, and slide content.

2. **AIGMV SDK**:
   - Is imported by ProjectCompanion agents and/or called via internal APIs.
   - Receives:
     - Evaluation configs.
     - Test datasets and runtime data (queries, answers, tool calls, etc.).
   - Returns:
     - Metrics and structured evaluation results consumed by ProjectCompanion, Notebook, and selected GenAI Suite tools.

3. **AIGMV Notebook**:
   - Connects to:
     - ProjectCompanion repositories (or a service that exposes their state).
     - Evaluation results produced by the SDK.
   - Provides:
     - Views (status, tasks, risks, documents).
     - Actions (trigger workflows, run evaluations, update plans).
   - Can launch or deep-link into relevant GenAI Suite tools for specific tasks.

4. **AIGMV GenAI Suite**:
   - Each app in the Suite:
     - Reads relevant context from ProjectCompanion outputs (ledger, logs, knowledge base, specs).
     - Produces outputs in standard locations/formats (e.g. draft emails, summaries, notes) that ProjectCompanion and Notebook can surface.
   - Apps may call:
     - LLMs directly (subject to policy),
     - AIGMV SDK (for evaluation-related functionality).

5. **Dev Teams (Optional SDK/API Use)**:
   - Can call:
     - AIGMV SDK directly (Python),
     - Or an internal Validation API built on top of the SDK,
   - To run early checks on their GenAI applications before formal MRM engagement.

---

## 7. Scope & Out of Scope (Platform Level)

### 7.1 In Scope

- GenAI / LLM validation projects (chatbots, RAG, agentic systems, guardrails).
- MRM-led validation engagements using the AIGMV toolchain.
- Early validation hooks usable by development teams via SDK/API.
- Productivity tools in the AIGMV GenAI Suite that:
  - Operate within bank policy,
  - Integrate with the platform’s context,
  - Support the validation lifecycle.

### 7.2 Out of Scope (for this master PRD)

- Detailed UI design of AIGMV Notebook (covered in Notebook PRD).  
- Detailed API specifications and metrics definitions for AIGMV SDK (covered in SDK PRD).  
- Low-level implementation details of ProjectCompanion (covered in its own PRD).  
- Detailed design and governance of individual GenAI Suite apps (each major app can have a lightweight spec).  
- Non-GenAI models (IRB, IFRS 9, stress testing) – may be onboarded later.

---

## 8. Success Metrics (Platform Level)

At the platform level, success will be measured by:

1. **Time-to-Start Reduction**
   - Reduce time to set up a new, policy-compliant validation project from days to **< 30 minutes**.

2. **Onboarding Time Reduction**
   - Reduce time for a new validator to become productive in an ongoing project from weeks to **< 1 day**.

3. **Documentation Effort Reduction**
   - Reduce manual effort to produce MVR + stakeholder slides by **≥ 50%**.

4. **Evaluation Reuse**
   - ≥ 70% of GenAI validations use standardized evaluations from AIGMV SDK rather than custom scripts.

5. **Adoption by Dev Teams**
   - Target % of GenAI dev teams using AIGMV SDK/API for early checks before MRM engagement (e.g., 30–50% in year one).

6. **Consistency & Auditability**
   - 100% of validations using the platform have:
     - A populated context ledger.
     - Traceable mapping from tests to policies.
     - Clear record of tools and SDK versions used.

7. **GenAI Suite Utilization**
   - Measurable reduction in time spent on “surrounding” tasks (emails, summaries, basic drafting).
   - Growing catalogue of Suite apps contributed or proposed by team members, with active usage across multiple projects.

---

## 9. Roadmap (High-Level)

**Phase 1 – Foundation (ProjectCompanion + Core SDK)**  
- Deliver:
  - ProjectCompanion template repo & CLI.
  - Context ledger, standard folder structure, basic CLI flows.
  - Core AIGMV SDK with RAG evaluation methods.
- Target:
  - Pilot on a small number of high-priority GenAI validations.

**Phase 2 – AIGMV Notebook v1, Expanded SDK & Initial GenAI Suite**  
- Deliver:
  - Read-only AIGMV Notebook with project overview and basic task views.
  - Additional SDK capabilities (agent evals, guardrail evals).
  - Stronger integration between ProjectCompanion and SDK (hook injection patterns).
  - First wave of GenAI Suite tools:
    - Standard email/status writers,
    - Paper/policy summarizers,
    - Meeting note helpers.
- Target:
  - Broader adoption within AIGMV team; initial visibility for stakeholders.
  - Early evidence of productivity lift from Suite tools.

**Phase 3 – Agentic Delegation, Dev Team Integration & Suite Expansion**  
- Deliver:
  - Full multi-agent workflows in AIGMV Notebook (suggested tasks, guided flows).
  - Internal Validation API on top of AIGMV SDK for dev teams.
  - Operationalized validation hooks within agent graphs and RAG pipelines.
  - Governance and contribution model for continuously expanding the GenAI Suite.
- Target:
  - Platform becomes the default way to run GenAI validation projects.
  - Dev teams routinely run pre-validation checks before MRM engagement.
  - A healthy, curated ecosystem of GenAI support tools used across projects.

