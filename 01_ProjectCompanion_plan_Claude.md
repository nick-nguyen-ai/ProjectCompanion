# ProjectCompanion Implementation Plan (Simplified Claude Code Architecture)

**Version:** 2.0
**Date:** December 2025
**Architecture:** Optimized for Claude Code native capabilities

---

## Executive Summary

This plan implements ProjectCompanion using a **simplified, Claude Code-native architecture** that maximizes reuse of built-in tools and minimizes custom infrastructure. Instead of building complex "agents," we use:

- **Slash Commands** for workflows (`/aigmv_init`, `/aigmv_sync`, etc.)
- **Skills** for domain knowledge (policies, templates, patterns)
- **Minimal Plugin** for code analysis (`/aigmv_dcr` - Deep Code Reviewer)
- **Native Tools** (Read, Write, Edit, Glob, Grep, Bash, Task)

This approach reduces complexity by ~60% while maintaining all required functionality.

---

## Architecture Overview

### Component Strategy

| Original Plan | Simplified Approach | Rationale |
|---------------|---------------------|-----------|
| Agent 1 (Workflow Manager) | 6 Slash Commands + 3 Skills | Workflows don't need persistent agents |
| Agent 2 (DeepCodeReviewer) | 1 Slash Command + 1 Plugin | Code analysis is a triggered workflow |
| Complex file-based IPC | Direct file read/write with atomic ledger | Simpler, leverages Claude's native file ops |
| Custom agent communication | Shared `context_ledger.json` | Single source of truth |
| Agent 3 (Notebook) | Unchanged (separate web app) | Already well-designed |

### Key Principles

1. **Commands = Workflows** - Each workflow is a slash command (markdown prompt)
2. **Skills = Knowledge** - Reusable documentation about policies, patterns
3. **Plugin = Complex Logic** - Python only for AST parsing (what Claude can't do)
4. **Ledger = State** - Single `context_ledger.json` with atomic writes

---

## Directory Structure

```
/ProjectCompanion/
│
├── .gitignore                    # Exclude data_ingest/*, .agent_core/memory/*, etc.
│
├── .claude/                      # CLAUDE CODE INTEGRATION
│   ├── commands/                 # Slash commands (workflows)
│   │   ├── aigmv_init.md        # Project initialization
│   │   ├── aigmv_sync.md        # Status sync from files
│   │   ├── aigmv_dcr.md         # Deep Code Review analysis
│   │   ├── aigmv_generate_mvr.md # MVR generation
│   │   ├── aigmv_generate_slides.md # Slides generation
│   │   └── aigmv_report.md      # Daily report
│   │
│   └── skills/                   # Domain knowledge
│       ├── context-ledger.md    # How to use context_ledger.json
│       ├── validation-planning.md # Validation plan templates
│       ├── policy-analysis.md   # Policy gap analysis patterns
│       ├── code-patterns.md     # GenAI code recognition
│       └── report-templates.md  # MVR & slide templates
│
├── .agent_core/                  # AGENT INFRASTRUCTURE
│   ├── config.yaml              # LLM settings, persona config
│   ├── context_ledger.json      # Single source of truth (atomic writes)
│   ├── memory/                  # Vector store (git-ignored)
│   │   └── chroma_db/
│   └── scripts/                 # Utilities
│       ├── __init__.py
│       ├── file_ops.py          # Atomic JSON operations
│       └── utils.py             # Common helpers
│
├── /data_ingest/                # TEMPORARY CACHE (git-ignored)
│   ├── .keep
│   ├── Master_Schedule.xlsx     # User-copied from shared drive
│   └── Issue_Log.csv            # User-copied issue tracker
│
├── /tools/                      # TOOLS & PLUGINS
│   ├── manifest.json            # Registry of reusable bank tools
│   ├── /active/                 # Git-ignored workspace for cloned tools
│   ├── /plugins/                # Embedded plugins (tracked)
│   │   └── /aigmv_dcr/         # Deep Code Reviewer plugin
│   │       ├── __init__.py
│   │       ├── analyzer.py      # AST analysis & graph construction
│   │       ├── framework_detector.py # Framework detection
│   │       ├── workflow_extractor.py # Agentic workflow extraction
│   │       ├── doc_aligner.py   # Documentation comparison
│   │       └── config.yaml      # Plugin config
│   └── /references/             # Reference repos (git-ignored)
│
├── /knowledge/                  # ALL DOCUMENTATION
│   ├── /standard/               # Template-provided (read-only)
│   │   ├── bank_policies_v2.pdf
│   │   ├── historical_risks.json
│   │   └── policy_summaries/policy_index.json
│   ├── /project/                # Project-specific
│   │   ├── prd.md
│   │   ├── context_summary.md
│   │   └── validation_plan.md   # Generated then curated
│   └── /reports/                # Generated reports
│       ├── system_map.json      # From /aigmv_dcr
│       ├── mvr_draft.md
│       └── stakeholder_slides.md
│
├── /dev_code/                   # TARGET APPLICATION CODE
│   └── (user places code to validate here)
│
├── /team_logs/                  # WORKSPACES
│   ├── /manager/
│   ├── /dev_01/
│   └── /agent/
│       └── activity.log         # All command execution logs
│
└── /notebook/                   # AIGMV NOTEBOOK (Unchanged)
    └── (Next.js app - see Phase 4)
```

---

## Phase 1: Foundation & Core Commands

### 1.1 Folder Structure Setup

**Action:** Create complete directory structure with `.keep` files and `.gitignore`

**Files to create:**
- `.gitignore` - Exclude `/data_ingest/*`, `/.agent_core/memory/*`, `/tools/active/*`, `/tools/references/*`, `/notebook/.next/*`, `/notebook/node_modules/*`
- All folder structure with `.keep` placeholders

### 1.2 Context Ledger Implementation

**File:** `.agent_core/scripts/file_ops.py`

**Purpose:** Atomic JSON operations for `context_ledger.json`

**Key functions:**
```python
def atomic_write_json(file_path: Path, data: dict) -> None:
    """Write JSON atomically (write to temp, then rename)"""

def read_context_ledger() -> dict:
    """Read context ledger with schema validation"""

def update_context_ledger(update_func: Callable) -> dict:
    """Update ledger atomically using a function"""
```

**Schema:**
```json
{
  "project_metadata": {
    "name": "",
    "risk_tier": "",
    "system_type": "",
    "template_version": "2.0",
    "created_at": "",
    "updated_at": ""
  },
  "team_members": [],
  "validation_plan": {
    "phases": [],
    "tests": []
  },
  "system_map": {},
  "findings": [],
  "reports": {
    "mvr_status": "",
    "slides_status": ""
  }
}
```

### 1.3 Skills Implementation

#### Skill 1: `context-ledger.md`

**Location:** `.claude/skills/context-ledger.md`

**Content:**
```markdown
---
description: How to read and write context_ledger.json safely
---

## Context Ledger Operations

### Location
`.agent_core/context_ledger.json`

### Atomic Write Pattern
ALWAYS use this pattern to prevent corruption:
1. Read current file
2. Modify in memory
3. Write to `.agent_core/context_ledger.json.tmp`
4. Rename tmp to final (atomic operation)

### Schema
{
  "project_metadata": { ... },
  "team_members": [],
  "validation_plan": { ... },
  "system_map": {},
  "findings": [],
  "reports": {}
}

### Update Rules
- Always preserve existing data
- Update `updated_at` timestamp
- Validate schema before writing
- Log all updates to `/team_logs/agent/activity.log`
```

#### Skill 2: `validation-planning.md`

**Location:** `.claude/skills/validation-planning.md`

**Content:**
```markdown
---
description: Validation plan templates and patterns by risk tier and system type
---

## Validation Planning Guide

### Plan Structure
1. Executive Summary
2. System Overview
3. Risk Assessment
4. Test Plan by Category
5. Schedule & Resources
6. Success Criteria

### Test Categories by System Type

#### RAG Systems
- Retrieval Quality (precision, recall, relevance)
- Groundedness (hallucination detection)
- Answer Quality (correctness, coherence)
- Latency & Performance

#### Agentic Systems
- Tool Usage Correctness
- Multi-step Reasoning
- Failure Recovery
- Safety & Guardrails

#### Guardrails
- PII Detection & Redaction
- Harmful Content Filtering
- Jailbreak Resistance
- Policy Compliance

### Risk Tier Templates
- **High Risk**: Full validation (all tests, extensive documentation)
- **Medium Risk**: Core tests + sampling
- **Low Risk**: Smoke tests + spot checks

### Policy Mapping
Map each test to relevant policy sections from `/knowledge/standard/bank_policies_v2.pdf`
```

#### Skill 3: `code-patterns.md`

**Location:** `.claude/skills/code-patterns.md`

**Content:**
```markdown
---
description: GenAI code pattern recognition guide
---

## Framework Detection Patterns

### LangChain
- Imports: `from langchain import`, `from langchain_*`
- Patterns: `Chain`, `Agent`, `Retriever`, `VectorStore`
- Key files: `chains/`, `agents/`, `retrievers/`

### LangGraph
- Imports: `from langgraph import`
- Patterns: `StateGraph`, `add_node`, `add_edge`
- Key indicators: graph-based workflow definitions

### Semantic Kernel
- Imports: `import semantic_kernel`
- Patterns: `Kernel`, `Plugin`, `Function`

### OpenAI Direct
- Imports: `import openai` or `from openai import`
- Patterns: `client.chat.completions.create()`

### Custom Frameworks
- Look for: Custom orchestration layers, REST API calls to LLM endpoints
- Pattern: HTTP calls to `/v1/chat/completions` or similar

## Agentic Workflow Indicators
- Multi-step reasoning loops
- Tool/function calling
- State management across turns
- Agent handoffs or routing
```

### 1.4 Command: `/aigmv_init` - Project Initialization

**File:** `.claude/commands/aigmv_init.md`

**Content:**
```markdown
---
description: Initialize a new AIGMV GenAI validation project
---

# AIGMV Project Initialization

Use the `context-ledger` and `validation-planning` skills.

## Step 1: Gather Information

Ask the user these questions:

1. **Project name?** (e.g., "Chatbot Validation Q1 2025")
2. **Application being validated?** (Brief description)
3. **Risk tier?** (Low / Medium / High)
4. **GenAI system type?** (Chatbot / RAG / Agentic / Guardrail)
5. **Team members?** (Names, roles, skills)
6. **Key stakeholders?** (Names, roles)
7. **Path to design document?** (User should copy to `/data_ingest/`)

## Step 2: Read Knowledge Base

Read all files in `/knowledge/standard/` to understand:
- Bank policies
- Historical risks
- Validation requirements

## Step 3: Create Context Ledger

Create `.agent_core/context_ledger.json` with:
- All project metadata from user responses
- Template version: "2.0"
- Timestamps (created_at, updated_at)

Use ATOMIC WRITE pattern (write to .tmp, then rename).

## Step 4: Generate Validation Plan

Based on risk tier and system type, generate `/knowledge/project/validation_plan.md` using the validation-planning skill.

Include:
- Test plan with all required tests
- Policy mappings
- Schedule outline
- Resource requirements

## Step 5: Policy Gap Analysis

Compare design document (if provided) against policies.
Create `/team_logs/manager/initial_gaps.md` with:
- Missing documentation
- Policy compliance gaps
- Recommended actions

## Step 6: Log Activity

Append to `/team_logs/agent/activity.log`:
```
[TIMESTAMP] /aigmv_init completed
- Project: [name]
- Risk tier: [tier]
- System type: [type]
- Validation plan created
- Initial gaps identified
```

## Step 7: Confirm

Tell the user:
✅ Project initialized successfully
📋 Validation plan: `/knowledge/project/validation_plan.md`
⚠️  Initial gaps: `/team_logs/manager/initial_gaps.md`
📊 Context ledger: `.agent_core/context_ledger.json`

Next step: Run `/aigmv_dcr` to analyze the codebase (if code is available).
```

### 1.5 Command: `/aigmv_sync` - Status Sync

**File:** `.claude/commands/aigmv_sync.md`

**Content:**
```markdown
---
description: Sync project status from schedule and issue tracker files
---

# AIGMV Status Sync

Use the `context-ledger` skill.

## Step 1: Verify Files

Check for these files in `/data_ingest/`:
- `Master_Schedule.xlsx` or `Master_Schedule.csv`
- `Issue_Log.csv`

If missing, ask user to copy them from the shared drive.

## Step 2: Read Schedule

Parse the schedule file to extract:
- Tasks with IDs, names, owners, status, due dates, priority
- Current progress

## Step 3: Read Issue Log

Parse the issue log to extract:
- Issues with IDs, descriptions, severity, status, owners
- Open vs. resolved issues

## Step 4: Update Context Ledger

Update `.agent_core/context_ledger.json` (ATOMIC WRITE):
- Add/update tasks in `validation_plan.tests`
- Add/update issues in `findings`
- Update `updated_at` timestamp

## Step 5: Generate Summary

Create a brief summary of changes:
- New tasks added: [count]
- Tasks status changed: [count]
- New issues: [count]
- Resolved issues: [count]

## Step 6: Log Activity

Append to `/team_logs/agent/activity.log`

## Step 7: Report

Tell the user:
✅ Status synced successfully
📊 [summary statistics]
🔍 Review context ledger for details
```

### 1.6 Command: `/aigmv_report` - Daily Report

**File:** `.claude/commands/aigmv_report.md`

**Content:**
```markdown
---
description: Generate daily progress report
---

# AIGMV Daily Report

## Step 1: Read Context

- Context ledger
- Team logs from `/team_logs/`
- Recent code changes (if applicable)

## Step 2: Summarize Activity

Generate summary covering:
- What was accomplished today
- Tasks completed
- Issues discovered or resolved
- Blockers or risks

## Step 3: Write Report

Create report in `/team_logs/[role]/YYYY-MM-DD_log.md`

Use this template:
```
# Daily Report - [Date]

## Summary
[Brief overview]

## Completed
- [Task 1]
- [Task 2]

## In Progress
- [Task 3]

## Issues
- [Issue 1]

## Next Steps
- [Action 1]
- [Action 2]

## Notes
[Any additional context]
```

## Step 4: Update Context Ledger

Mark completed tasks in context ledger.

## Step 5: Confirm

Tell the user:
✅ Daily report created at `/team_logs/[role]/YYYY-MM-DD_log.md`
```

---

## Phase 2: Deep Code Reviewer Plugin

### 2.1 Plugin: `/aigmv_dcr` - Deep Code Reviewer

**Location:** `/tools/plugins/aigmv_dcr/`

**Purpose:** Framework-agnostic code analysis and agentic workflow extraction (based on Deep Code Reviewer PRD v1.0)

#### Core Modules

**File: `analyzer.py`**
```python
"""
Core AST analysis and graph construction.
Parses Python code to build dependency graphs.
"""

import ast
from pathlib import Path
from typing import Dict, List
import json

class CodeAnalyzer:
    def __init__(self, code_path: Path):
        self.code_path = code_path
        self.graph = {
            "nodes": [],
            "edges": []
        }

    def analyze(self) -> Dict:
        """
        Main analysis entry point.
        Returns workflow graph JSON.
        """
        # 1. Scan all Python files
        # 2. Extract functions, classes, imports
        # 3. Build call graph
        # 4. Identify LLM calls
        # 5. Return structured JSON
        pass

    def extract_functions(self, file_path: Path) -> List[Dict]:
        """Extract function definitions using AST"""
        pass

    def extract_imports(self, file_path: Path) -> List[str]:
        """Extract import statements"""
        pass

    def build_call_graph(self) -> Dict:
        """Build function call graph"""
        pass
```

**File: `framework_detector.py`**
```python
"""
Detect GenAI frameworks and patterns.
Framework-agnostic detection based on import patterns and code signatures.
"""

from typing import List, Dict
from pathlib import Path

class FrameworkDetector:
    FRAMEWORKS = {
        "langchain": {
            "imports": ["langchain", "langchain_*"],
            "patterns": ["Chain", "Agent", "Retriever"]
        },
        "langgraph": {
            "imports": ["langgraph"],
            "patterns": ["StateGraph", "add_node", "add_edge"]
        },
        "semantic_kernel": {
            "imports": ["semantic_kernel"],
            "patterns": ["Kernel", "Plugin"]
        },
        "openai": {
            "imports": ["openai"],
            "patterns": ["client.chat.completions"]
        }
    }

    def detect(self, code_path: Path) -> List[str]:
        """
        Detect which frameworks are used.
        Returns list of framework names.
        """
        pass

    def classify_components(self, graph: Dict) -> Dict:
        """
        Classify graph nodes by framework and component type.
        """
        pass
```

**File: `workflow_extractor.py`**
```python
"""
Extract agentic workflow patterns.
Identifies multi-step reasoning, tool calls, state management.
"""

from typing import Dict, List

class WorkflowExtractor:
    def __init__(self, graph: Dict, frameworks: List[str]):
        self.graph = graph
        self.frameworks = frameworks

    def extract_workflows(self) -> Dict:
        """
        Identify agentic workflow patterns:
        - Multi-step chains
        - Tool calling sequences
        - State management
        - Agent handoffs

        Returns augmented graph with workflow annotations.
        """
        pass

    def identify_llm_calls(self) -> List[Dict]:
        """Find all LLM API calls in code"""
        pass

    def identify_rag_components(self) -> List[Dict]:
        """Find RAG components (retrievers, vector stores)"""
        pass

    def identify_eval_hooks(self) -> List[Dict]:
        """
        Suggest evaluation hook insertion points.
        Returns list of candidate locations with justification.
        """
        pass
```

**File: `doc_aligner.py`**
```python
"""
Compare code against documentation.
Uses semantic comparison to identify gaps.
"""

from pathlib import Path
from typing import Dict, List

class DocAligner:
    def __init__(self, graph: Dict, doc_path: Path):
        self.graph = graph
        self.doc_path = doc_path

    def align(self) -> Dict:
        """
        Compare discovered workflow against design docs.

        Returns:
        {
            "alignment_score": float,
            "documented_components": [],
            "undocumented_components": [],
            "misaligned_behaviors": []
        }
        """
        pass
```

**File: `config.yaml`**
```yaml
# Deep Code Reviewer Plugin Configuration

version: "1.0"
name: "AIGMV Deep Code Reviewer"

parsing:
  max_file_size_mb: 10
  ignore_patterns:
    - "*/tests/*"
    - "*/test_*"
    - "*/__pycache__/*"
    - "*/node_modules/*"

frameworks:
  - langchain
  - langgraph
  - semantic_kernel
  - openai
  - anthropic
  - custom

output:
  system_map: "knowledge/reports/system_map.json"
  alignment_report: "knowledge/reports/alignment_report.json"
  eval_hooks: "knowledge/reports/eval_hooks.json"

analysis:
  include_call_graph: true
  include_data_flow: true
  include_eval_hooks: true
  semantic_comparison: true
```

#### Plugin Entry Point

**File: `__init__.py`**
```python
"""
AIGMV Deep Code Reviewer Plugin
Entry point for code analysis.
"""

from pathlib import Path
from .analyzer import CodeAnalyzer
from .framework_detector import FrameworkDetector
from .workflow_extractor import WorkflowExtractor
from .doc_aligner import DocAligner
import json

def analyze_codebase(
    code_path: Path,
    design_doc_path: Path = None,
    output_dir: Path = None
) -> Dict:
    """
    Main analysis function.

    Args:
        code_path: Path to codebase (e.g., /dev_code/)
        design_doc_path: Optional path to design document
        output_dir: Where to write outputs (default: /knowledge/reports/)

    Returns:
        Analysis results dict
    """

    # Step 1: Parse code and build graph
    analyzer = CodeAnalyzer(code_path)
    graph = analyzer.analyze()

    # Step 2: Detect frameworks
    detector = FrameworkDetector()
    frameworks = detector.detect(code_path)
    graph = detector.classify_components(graph)

    # Step 3: Extract workflows
    extractor = WorkflowExtractor(graph, frameworks)
    workflow_graph = extractor.extract_workflows()
    eval_hooks = extractor.identify_eval_hooks()

    # Step 4: Align with documentation (if provided)
    alignment = None
    if design_doc_path:
        aligner = DocAligner(workflow_graph, design_doc_path)
        alignment = aligner.align()

    # Step 5: Write outputs
    if output_dir is None:
        output_dir = Path("knowledge/reports")

    output_dir.mkdir(parents=True, exist_ok=True)

    with open(output_dir / "system_map.json", "w") as f:
        json.dump(workflow_graph, f, indent=2)

    if alignment:
        with open(output_dir / "alignment_report.json", "w") as f:
            json.dump(alignment, f, indent=2)

    with open(output_dir / "eval_hooks.json", "w") as f:
        json.dump(eval_hooks, f, indent=2)

    return {
        "graph": workflow_graph,
        "frameworks": frameworks,
        "alignment": alignment,
        "eval_hooks": eval_hooks
    }
```

### 2.2 Command: `/aigmv_dcr` - Invoke Deep Code Reviewer

**File:** `.claude/commands/aigmv_dcr.md`

**Content:**
```markdown
---
description: Analyze codebase with Deep Code Reviewer plugin
---

# AIGMV Deep Code Review

Use the `code-patterns` skill.

## Step 1: Verify Code Location

Check if code exists in `/dev_code/` directory.
If not, ask user to:
- Copy code to `/dev_code/`, OR
- Provide path to existing codebase

## Step 2: Check for Design Doc

Look for design document in `/data_ingest/`.
Ask user if one exists and where it is.

## Step 3: Run Plugin

Execute the Deep Code Reviewer plugin:

```bash
python tools/plugins/aigmv_dcr/__init__.py \
  --code-path /dev_code \
  --design-doc /data_ingest/design_doc.md \
  --output knowledge/reports/
```

## Step 4: Read Results

Read the generated files:
- `knowledge/reports/system_map.json` - Workflow graph
- `knowledge/reports/alignment_report.json` - Documentation comparison (if doc provided)
- `knowledge/reports/eval_hooks.json` - Suggested evaluation hook points

## Step 5: Summarize Findings

Create a human-readable summary:

### Frameworks Detected
[List detected frameworks]

### Agentic Workflows Found
[List discovered workflows with descriptions]

### LLM Calls
[List all LLM API calls found]

### RAG Components
[List retrieval components if found]

### Documentation Alignment (if applicable)
- Alignment score: X%
- Undocumented components: [list]
- Misaligned behaviors: [list]

### Recommended Evaluation Hooks
[List suggested hook points with justification]

## Step 6: Update Context Ledger

Update `.agent_core/context_ledger.json` (ATOMIC WRITE):
- Add system_map reference
- Add detected frameworks
- Add analysis timestamp

## Step 7: Log Activity

Append to `/team_logs/agent/activity.log`

## Step 8: Suggest Next Steps

Tell the user:
✅ Code analysis complete
📊 System map: `knowledge/reports/system_map.json`
🔍 Review findings above
💡 Next: Update validation plan based on discovered workflows
```

---

## Phase 3: Report Generation Commands

### 3.1 Skill: `report-templates.md`

**File:** `.claude/skills/report-templates.md`

**Content:**
```markdown
---
description: MVR and slide deck templates
---

## Model Validation Report (MVR) Template

### Structure
1. Executive Summary
2. Scope & Objectives
3. System Description
4. Data Quality Assessment
5. Model Performance Evaluation
6. Limitations & Assumptions
7. Findings & Recommendations
8. Approval & Sign-off

### Required Sections by Risk Tier

**High Risk:**
- All sections required
- Detailed evidence for each finding
- Policy mapping table
- Full test results appendix

**Medium Risk:**
- Core sections + sampling evidence
- Key findings only
- Summary policy mapping

**Low Risk:**
- Executive summary + key findings
- Reference to detailed test logs

### Evidence Requirements
- Each finding must cite specific test results
- Include metrics, screenshots, or log excerpts
- Reference policy clauses addressed

## Stakeholder Slide Deck Template

### Structure
1. Title & Overview (1 slide)
2. System Description (2-3 slides)
3. Validation Approach (1-2 slides)
4. Key Findings (3-5 slides)
5. Recommendations (1-2 slides)
6. Next Steps (1 slide)

### Visual Guidelines
- Use diagrams from system_map.json
- Include risk heat maps
- Show before/after metrics
- Highlight policy compliance status
```

### 3.2 Command: `/aigmv_generate_mvr` - Generate MVR

**File:** `.claude/commands/aigmv_generate_mvr.md`

**Content:**
```markdown
---
description: Generate Model Validation Report draft
---

# AIGMV Generate MVR

Use the `report-templates` and `context-ledger` skills.

## Step 1: Gather Context

Read:
- `.agent_core/context_ledger.json`
- `/knowledge/project/validation_plan.md`
- `/knowledge/reports/system_map.json`
- All files in `/team_logs/`
- `/knowledge/standard/bank_policies_v2.pdf`

## Step 2: Determine Report Scope

Based on risk tier in context ledger, select appropriate template depth.

## Step 3: Generate MVR

Create `/knowledge/reports/mvr_draft.md` with:

1. **Executive Summary**
   - Project name, system type, risk tier
   - High-level findings
   - Overall recommendation

2. **Scope & Objectives**
   - What was validated
   - Validation approach
   - Timeline

3. **System Description**
   - Based on system_map.json
   - Frameworks used
   - Agentic workflow diagram
   - Key components

4. **Validation Activities**
   - Tests performed (from validation_plan.md)
   - Evidence gathered (from team_logs)
   - Results summary

5. **Findings**
   - Issues discovered (from context_ledger.findings)
   - Severity assessment
   - Evidence citations

6. **Policy Compliance**
   - Policy mapping table
   - Compliance status by requirement

7. **Recommendations**
   - Required actions
   - Optional improvements
   - Timeline suggestions

8. **Approval Section**
   - Signature blocks (template)

## Step 4: Update Context Ledger

Update `reports.mvr_status = "Draft"`

## Step 5: Log Activity

Append to `/team_logs/agent/activity.log`

## Step 6: Inform User

Tell the user:
✅ MVR draft created at `/knowledge/reports/mvr_draft.md`
📝 Please review and edit as needed
🔄 Status: Draft (requires human review and approval)
```

### 3.3 Command: `/aigmv_generate_slides` - Generate Slides

**File:** `.claude/commands/aigmv_generate_slides.md`

**Content:**
```markdown
---
description: Generate stakeholder slide deck
---

# AIGMV Generate Slides

Use the `report-templates` and `context-ledger` skills.

## Step 1: Read MVR

Read the generated MVR from `/knowledge/reports/mvr_draft.md`

If MVR doesn't exist, suggest running `/aigmv_generate_mvr` first.

## Step 2: Read Context

- Context ledger
- System map
- Validation plan

## Step 3: Generate Slides

Create `/knowledge/reports/stakeholder_slides.md` in markdown format suitable for export to PowerPoint.

Use this structure:
```
# Slide 1: Title
[Project name]
Model Validation Summary
[Date]

# Slide 2: System Overview
[Diagram from system_map.json]
[Brief description]

# Slide 3: Validation Scope
- Objective
- Approach
- Timeline

# Slide 4-6: Key Findings
[One finding per slide with visual]

# Slide 7: Recommendations
[Prioritized list]

# Slide 8: Next Steps
[Timeline and actions]
```

Include placeholders for:
- Diagrams (reference system_map.json)
- Metrics tables
- Risk heatmaps

## Step 4: Update Context Ledger

Update `reports.slides_status = "Draft"`

## Step 5: Log Activity

## Step 6: Inform User

Tell the user:
✅ Slides created at `/knowledge/reports/stakeholder_slides.md`
📊 Export to PowerPoint for presentation
🔄 Status: Draft
```

---

## Phase 4: Notebook Integration (Unchanged)

**Note:** The Notebook component (Agent 3) remains as designed in the original PRD:
- Next.js application in `/notebook/`
- LangChain DeepAgent backend
- AG-UI for dynamic component rendering
- Reads context from ledger and reports

This phase is not impacted by the simplified architecture and can proceed as originally planned.

---

## Implementation Sequence

### Week 1: Foundation
1. ✅ Create folder structure
2. ✅ Implement `file_ops.py` (atomic writes)
3. ✅ Create all 5 skills
4. ✅ Implement `/aigmv_init` command

### Week 2: Core Workflows
5. ✅ Implement `/aigmv_sync` command
6. ✅ Implement `/aigmv_report` command
7. ✅ Test init + sync workflow

### Week 3: Deep Code Reviewer
8. ✅ Implement `/aigmv_dcr` plugin core (analyzer.py)
9. ✅ Implement framework_detector.py
10. ✅ Implement workflow_extractor.py

### Week 4: DCR Completion
11. ✅ Implement doc_aligner.py
12. ✅ Create `/aigmv_dcr` command
13. ✅ Test complete analysis workflow

### Week 5: Reporting
14. ✅ Create report-templates skill
15. ✅ Implement `/aigmv_generate_mvr` command
16. ✅ Implement `/aigmv_generate_slides` command

### Week 6: Integration Testing
17. ✅ End-to-end workflow test (init → analyze → sync → report)
18. ✅ Test with sample GenAI codebase
19. ✅ Validate atomic writes and ledger integrity

### Week 7-10: Notebook (Original Plan)
- Next.js setup
- Agent 3 implementation
- AG-UI integration
- (Follow original PRD Phase 4)

---

## Testing Strategy (Comprehensive)

### Test Framework Structure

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
│   ├── integration_helpers.py      # Setup/teardown for integration tests
│   └── generators.py               # Test data generators
│
├── data/                            # Test simulation data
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
│   │   ├── chatbot_design.md
│   │   └── rag_system_design.md
│   ├── team_members.json           # Test team member profiles
│   ├── tasks.json                  # Test task definitions
│   ├── Master_Schedule.csv         # Test schedule data
│   └── Issue_Log.csv               # Test issue log data
│
├── unit/                            # Unit tests (fast, < 1 min total)
│   ├── __init__.py
│   ├── test_file_ops.py            # Test atomic writes
│   ├── test_analyzer.py            # Test AST analyzer
│   ├── test_framework_detector.py  # Test framework detection
│   ├── test_workflow_extractor.py  # Test workflow extraction
│   ├── test_doc_aligner.py         # Test doc comparison
│   └── test_schema_validation.py   # Test ledger schema
│
├── integration/                     # Integration tests (medium, < 5 min)
│   ├── __init__.py
│   ├── test_command_init.py        # Test /aigmv_init workflow
│   ├── test_command_sync.py        # Test /aigmv_sync workflow
│   ├── test_command_dcr.py         # Test /aigmv_dcr workflow
│   ├── test_command_report.py      # Test /aigmv_report workflow
│   ├── test_ledger_operations.py   # Test ledger read/write
│   └── test_plugin_integration.py  # Test plugin + command integration
│
└── e2e/                             # End-to-end tests (slow, < 30 min)
    ├── __init__.py
    ├── test_full_lifecycle.py      # Complete project lifecycle
    ├── test_multi_framework.py     # Multi-framework detection
    ├── test_concurrent_access.py   # Concurrent ledger writes
    ├── test_documentation_alignment.py # Doc comparison
    ├── test_failure_scenarios.py   # Negative test cases
    └── test_performance.py         # Performance benchmarks
```

---

### Test Data Specifications

#### 1. Team Members (`/tests/data/team_members.json`)

```json
{
  "members": [
    {
      "name": "Alice Manager",
      "role": "manager",
      "skills": ["project_management", "reporting", "policy_interpretation"],
      "email": "alice.manager@test.bank.com"
    },
    {
      "name": "Bob Validator",
      "role": "validator",
      "skills": ["rag_evaluation", "guardrail_testing", "code_review"],
      "email": "bob.validator@test.bank.com"
    },
    {
      "name": "Carol Engineer",
      "role": "engineer",
      "skills": ["langchain", "python", "agentic_workflows"],
      "email": "carol.engineer@test.bank.com"
    }
  ]
}
```

#### 2. Tasks (`/tests/data/tasks.json`)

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
    },
    {
      "id": "T003",
      "title": "Code Review",
      "description": "Review codebase structure and framework usage",
      "owner": "Carol Engineer",
      "status": "in_progress",
      "due_date": "2025-01-18",
      "priority": "high",
      "dependencies": [],
      "source": "validation_plan.md"
    }
  ]
}
```

#### 3. Schedule CSV (`/tests/data/Master_Schedule.csv`)

```csv
Task ID,Task Name,Owner,Status,Due Date,Priority
T001,Initial Validation Plan,Alice Manager,In Progress,2025-01-15,High
T002,RAG Pipeline Analysis,Bob Validator,Not Started,2025-01-20,High
T003,Guardrail Testing,Bob Validator,Not Started,2025-01-25,Medium
T004,Code Review,Carol Engineer,In Progress,2025-01-18,High
T005,MVR Draft,Alice Manager,Not Started,2025-02-01,High
```

#### 4. Issue Log CSV (`/tests/data/Issue_Log.csv`)

```csv
Issue ID,Description,Severity,Status,Owner,Opened Date,Resolved Date
I001,Missing PII detection in RAG pipeline,High,Open,Bob Validator,2025-01-10,
I002,Guardrail timeout too short,Medium,Open,Carol Engineer,2025-01-12,
I003,Documentation incomplete,Low,Resolved,Alice Manager,2025-01-08,2025-01-14
I004,Hallucination detected in test case 3,High,Open,Bob Validator,2025-01-13,
```

#### 5. Governance Standards (`/tests/data/knowledge/standard/bank_policies_v2.md`)

```markdown
# Bank Model Risk Management Policies v2.0

## GenAI Validation Requirements

### 1. Documentation Standards
- Design documents must include system architecture diagrams
- All LLM calls must be documented with prompt templates
- RAG pipelines must document retrieval strategies

### 2. Testing Requirements
#### High Risk Systems
- Minimum 1000 test queries
- Coverage across all user intents
- Adversarial testing (jailbreak attempts)
- Performance benchmarks (latency, throughput)

#### Medium Risk Systems
- Minimum 500 test queries
- Core functionality coverage
- Basic safety testing

#### Low Risk Systems
- Minimum 100 test queries
- Smoke testing only

### 3. Safety & Guardrails
- PII detection and redaction mandatory
- Harmful content filtering required
- Rate limiting and abuse prevention

### 4. Approval Requirements
- High Risk: VP-level approval required
- Medium Risk: Director approval
- Low Risk: Manager approval
```

#### 6. Historical Risks (`/tests/data/knowledge/standard/historical_risks.json`)

```json
{
  "risks": [
    {
      "category": "RAG",
      "risk_type": "Retrieval Quality",
      "description": "Low retrieval precision leading to irrelevant context",
      "frequency": "Common",
      "severity": "Medium",
      "mitigation": "Implement reranking and relevance scoring with threshold tuning"
    },
    {
      "category": "Guardrails",
      "risk_type": "Jailbreak Vulnerability",
      "description": "Model susceptible to prompt injection attacks",
      "frequency": "Occasional",
      "severity": "High",
      "mitigation": "Implement input sanitization, output validation, and adversarial testing"
    },
    {
      "category": "Agentic",
      "risk_type": "Tool Misuse",
      "description": "Agent calls inappropriate tools or with incorrect parameters",
      "frequency": "Common",
      "severity": "Medium",
      "mitigation": "Tool call validation, parameter schema enforcement, human-in-the-loop for critical actions"
    }
  ]
}
```

#### 7. Sample Codebase - LangChain RAG App (`/tests/data/sample_codebase/langchain_rag_app/`)

```python
# main.py - Sample LangChain RAG application for testing
from langchain.chains import RetrievalQA
from langchain.vectorstores import Chroma
from langchain.embeddings import OpenAIEmbeddings
from langchain_anthropic import ChatAnthropic

class RAGChatbot:
    def __init__(self):
        self.embeddings = OpenAIEmbeddings()
        self.vectorstore = Chroma(
            persist_directory="./chroma_db",
            embedding_function=self.embeddings
        )
        self.llm = ChatAnthropic(model="claude-sonnet-4")
        self.qa_chain = RetrievalQA.from_chain_type(
            llm=self.llm,
            retriever=self.vectorstore.as_retriever(search_kwargs={"k": 5})
        )

    def query(self, question: str) -> str:
        return self.qa_chain.run(question)
```

---

### Unit Tests (Coverage Target: > 80%)

#### Test: `test_file_ops.py`

```python
import pytest
from pathlib import Path
import json
from agent_core.scripts.file_ops import (
    atomic_write_json,
    read_context_ledger,
    update_context_ledger
)

def test_atomic_write_creates_temp_file(tmp_path):
    """Test that atomic write creates temporary file"""
    target = tmp_path / "test.json"
    data = {"test": "value"}

    atomic_write_json(target, data)

    assert target.exists()
    assert not (tmp_path / "test.json.tmp").exists()  # Temp file cleaned up

def test_atomic_write_preserves_data(tmp_path):
    """Test data integrity after atomic write"""
    target = tmp_path / "test.json"
    data = {"key": "value", "nested": {"item": 123}}

    atomic_write_json(target, data)

    with open(target) as f:
        result = json.load(f)
    assert result == data

def test_concurrent_writes_no_corruption(tmp_path):
    """Test that concurrent writes don't corrupt file"""
    # Test with threading or multiprocessing
    # Verify ledger integrity after concurrent writes
    pass

def test_schema_validation_valid_ledger():
    """Test that valid ledger passes schema validation"""
    valid_ledger = {
        "project_metadata": {
            "name": "Test Project",
            "risk_tier": "High",
            "system_type": "RAG"
        }
    }
    # Should not raise
    assert validate_ledger_schema(valid_ledger) == True

def test_schema_validation_invalid_ledger():
    """Test that invalid ledger fails schema validation"""
    invalid_ledger = {"random": "data"}
    with pytest.raises(ValidationError):
        validate_ledger_schema(invalid_ledger)
```

#### Test: `test_framework_detector.py`

```python
import pytest
from pathlib import Path
from tools.plugins.aigmv_dcr.framework_detector import FrameworkDetector

def test_detect_langchain(sample_langchain_code):
    """Test detection of LangChain framework"""
    detector = FrameworkDetector()
    frameworks = detector.detect(sample_langchain_code)
    assert "langchain" in frameworks

def test_detect_multiple_frameworks(sample_multi_framework_code):
    """Test detection of multiple frameworks"""
    detector = FrameworkDetector()
    frameworks = detector.detect(sample_multi_framework_code)
    assert "langchain" in frameworks
    assert "openai" in frameworks

def test_classify_rag_components():
    """Test classification of RAG components"""
    detector = FrameworkDetector()
    graph = {...}  # Mock graph
    classified = detector.classify_components(graph)
    assert any(node["type"] == "retriever" for node in classified["nodes"])
```

---

### Integration Tests (Coverage Target: 100% of Commands)

#### Test: `test_command_init.py`

```python
import pytest
from pathlib import Path
from tests.fixtures.integration_helpers import setup_test_project

def test_aigmv_init_creates_ledger(test_project_dir):
    """Test that /aigmv_init creates context ledger"""
    # Mock user responses to Socratic questions
    responses = {
        "project_name": "Test Chatbot Validation",
        "risk_tier": "High",
        "system_type": "Chatbot"
    }

    # Execute /aigmv_init command (mocked)
    result = execute_command("/aigmv_init", responses)

    # Verify ledger created
    ledger_path = test_project_dir / ".agent_core/context_ledger.json"
    assert ledger_path.exists()

    # Verify ledger content
    with open(ledger_path) as f:
        ledger = json.load(f)
    assert ledger["project_metadata"]["name"] == "Test Chatbot Validation"
    assert ledger["project_metadata"]["risk_tier"] == "High"

def test_aigmv_init_generates_validation_plan(test_project_dir):
    """Test that /aigmv_init generates validation plan"""
    # Execute command
    execute_command("/aigmv_init", {...})

    # Verify plan created
    plan_path = test_project_dir / "knowledge/project/validation_plan.md"
    assert plan_path.exists()

    # Verify plan content includes required sections
    plan_content = plan_path.read_text()
    assert "## Test Plan" in plan_content
    assert "## Risk Assessment" in plan_content
```

#### Test: `test_command_dcr.py`

```python
def test_aigmv_dcr_analyzes_langchain_code(sample_langchain_app):
    """Test that /aigmv_dcr analyzes LangChain code"""
    # Execute command
    result = execute_command("/aigmv_dcr", {"code_path": sample_langchain_app})

    # Verify system map created
    system_map_path = Path("knowledge/reports/system_map.json")
    assert system_map_path.exists()

    # Verify frameworks detected
    with open(system_map_path) as f:
        system_map = json.load(f)
    assert "langchain" in system_map["frameworks"]
    assert len(system_map["nodes"]) > 0

def test_aigmv_dcr_identifies_eval_hooks(sample_rag_app):
    """Test that /aigmv_dcr identifies evaluation hook points"""
    result = execute_command("/aigmv_dcr", {"code_path": sample_rag_app})

    hooks_path = Path("knowledge/reports/eval_hooks.json")
    with open(hooks_path) as f:
        hooks = json.load(f)

    # Should find pre-retrieval and post-generation hooks
    assert any(hook["location"] == "pre_retrieval" for hook in hooks)
    assert any(hook["location"] == "post_generation" for hook in hooks)
```

---

### End-to-End Tests (Coverage Target: 100% of Critical Journeys)

#### Test: `test_full_lifecycle.py`

```python
@pytest.mark.e2e
def test_complete_validation_lifecycle(test_env):
    """Test complete validation lifecycle from init to report"""

    # Phase 1: Initialize
    init_result = execute_command("/aigmv_init", {
        "project_name": "E2E Test Project",
        "risk_tier": "High",
        "system_type": "RAG"
    })
    assert init_result["status"] == "success"

    # Phase 2: Analyze code
    dcr_result = execute_command("/aigmv_dcr", {
        "code_path": test_env["sample_codebase"]
    })
    assert dcr_result["status"] == "success"
    assert Path("knowledge/reports/system_map.json").exists()

    # Phase 3: Sync status
    sync_result = execute_command("/aigmv_sync", {})
    assert sync_result["status"] == "success"

    # Phase 4: Generate MVR
    mvr_result = execute_command("/aigmv_generate_mvr", {})
    assert mvr_result["status"] == "success"
    assert Path("knowledge/reports/mvr_draft.md").exists()

    # Phase 5: Generate slides
    slides_result = execute_command("/aigmv_generate_slides", {})
    assert slides_result["status"] == "success"
    assert Path("knowledge/reports/stakeholder_slides.md").exists()

    # Verify ledger integrity throughout
    with open(".agent_core/context_ledger.json") as f:
        ledger = json.load(f)
    assert ledger["reports"]["mvr_status"] == "Draft"
    assert ledger["reports"]["slides_status"] == "Draft"
```

#### Test: `test_concurrent_access.py`

```python
@pytest.mark.e2e
@pytest.mark.slow
def test_concurrent_ledger_updates_no_corruption():
    """Test that concurrent commands don't corrupt ledger"""
    import threading
    import time

    def update_ledger_task(task_id):
        for i in range(10):
            execute_command("/aigmv_sync", {})
            time.sleep(0.1)

    # Launch 5 concurrent threads
    threads = [threading.Thread(target=update_ledger_task, args=(i,))
               for i in range(5)]

    for t in threads:
        t.start()
    for t in threads:
        t.join()

    # Verify ledger is not corrupted
    with open(".agent_core/context_ledger.json") as f:
        ledger = json.load(f)

    # Should have valid schema
    assert validate_ledger_schema(ledger)
    # Should have all updates
    assert "updated_at" in ledger["project_metadata"]
```

#### Test: `test_failure_scenarios.py`

```python
@pytest.mark.e2e
def test_malformed_csv_graceful_handling():
    """Test that malformed CSV doesn't crash /aigmv_sync"""
    # Create malformed CSV
    with open("data_ingest/Master_Schedule.csv", "w") as f:
        f.write("Invalid,CSV,Format\n")
        f.write("Missing,Columns\n")

    result = execute_command("/aigmv_sync", {})

    # Should handle gracefully, not crash
    assert result["status"] == "error"
    assert "malformed" in result["message"].lower()

def test_missing_permissions_handled():
    """Test handling of missing file permissions"""
    # Make ledger read-only
    ledger_path = Path(".agent_core/context_ledger.json")
    ledger_path.chmod(0o444)

    result = execute_command("/aigmv_sync", {})

    assert result["status"] == "error"
    assert "permission" in result["message"].lower()

    # Cleanup
    ledger_path.chmod(0o644)

def test_plugin_crash_recovery():
    """Test that plugin crash is handled gracefully"""
    # Provide code that will crash the analyzer
    bad_code = Path("dev_code/crash_test.py")
    bad_code.write_text("import sys\nsys.exit(1)")

    result = execute_command("/aigmv_dcr", {})

    # Should report error, not crash entire system
    assert result["status"] == "error"
    assert Path("team_logs/agent/activity.log").read_text().count("ERROR") > 0
```

#### Test: `test_performance.py`

```python
@pytest.mark.e2e
@pytest.mark.slow
@pytest.mark.performance
def test_large_codebase_analysis_performance():
    """Test that 2M LOC codebase is analyzed within 10 minutes"""
    import time

    large_codebase = generate_large_codebase(loc=2_000_000)

    start_time = time.time()
    result = execute_command("/aigmv_dcr", {"code_path": large_codebase})
    elapsed = time.time() - start_time

    assert result["status"] == "success"
    assert elapsed < 600, f"Analysis took {elapsed:.1f}s, expected < 600s"

def test_memory_usage_under_limit():
    """Test that memory usage stays under 4GB during analysis"""
    import psutil
    import os

    process = psutil.Process(os.getpid())
    initial_memory = process.memory_info().rss / 1024 / 1024 / 1024  # GB

    execute_command("/aigmv_dcr", {"code_path": "tests/data/sample_codebase"})

    peak_memory = process.memory_info().rss / 1024 / 1024 / 1024
    memory_used = peak_memory - initial_memory

    assert memory_used < 4.0, f"Used {memory_used:.2f}GB, expected < 4GB"
```

---

### Mock Strategy for LLM Calls

**Problem:** Commands and doc alignment involve LLM reasoning. How to test deterministically?

**Solution: Hybrid Approach**

1. **Unit Tests**: Mock all LLM calls
   ```python
   @pytest.fixture
   def mock_llm():
       with patch('langchain_anthropic.ChatAnthropic') as mock:
           mock.return_value.invoke.return_value = {
               "output": "Mocked response"
           }
           yield mock
   ```

2. **Integration Tests**: Use deterministic LLM (temperature=0, fixed prompts)
   - Validate output structure, not exact content
   - Use regex or schema validation
   ```python
   def test_mvr_generation_structure():
       result = execute_command("/aigmv_generate_mvr", {})
       mvr_content = Path("knowledge/reports/mvr_draft.md").read_text()

       # Validate structure, not exact wording
       assert re.search(r"## Executive Summary", mvr_content)
       assert re.search(r"## Findings", mvr_content)
       assert len(mvr_content) > 1000  # Reasonable length
   ```

3. **E2E Tests**: Real LLM with recorded responses (cassette pattern)
   - Record first run responses
   - Replay on subsequent runs
   ```python
   @pytest.mark.vcr()  # Using vcrpy library
   def test_full_lifecycle_with_llm():
       # Responses recorded to cassettes/test_full_lifecycle.yaml
       # Replayed on subsequent runs
       pass
   ```

---

### Test Fixtures (`/tests/fixtures/`)

#### `context_ledger_fixture.py`

```python
import pytest
import json
from pathlib import Path

@pytest.fixture
def empty_context_ledger():
    """Minimal valid context ledger"""
    return {
        "project_metadata": {
            "name": "",
            "risk_tier": "",
            "system_type": "",
            "template_version": "2.0",
            "created_at": "",
            "updated_at": ""
        },
        "team_members": [],
        "validation_plan": {"phases": [], "tests": []},
        "system_map": {},
        "findings": [],
        "reports": {"mvr_status": "", "slides_status": ""}
    }

@pytest.fixture
def populated_context_ledger(empty_context_ledger):
    """Context ledger with test data"""
    ledger = empty_context_ledger.copy()
    ledger["project_metadata"]["name"] = "Test Project"
    ledger["project_metadata"]["risk_tier"] = "High"
    ledger["team_members"] = [
        {"name": "Alice Manager", "role": "manager"}
    ]
    return ledger
```

#### `integration_helpers.py`

```python
from pathlib import Path
import shutil
import json

def setup_test_project(tmp_path):
    """Create complete test project structure"""
    # Create folder structure
    folders = [
        ".agent_core/scripts",
        ".agent_core/memory",
        ".claude/commands",
        ".claude/skills",
        "data_ingest",
        "knowledge/standard",
        "knowledge/project",
        "knowledge/reports",
        "team_logs/manager",
        "team_logs/agent",
        "tools/plugins/aigmv_dcr"
    ]
    for folder in folders:
        (tmp_path / folder).mkdir(parents=True, exist_ok=True)

    # Copy test data
    copy_test_data(tmp_path)

    return tmp_path

def teardown_test_project(project_path):
    """Clean up test project"""
    if project_path.exists():
        shutil.rmtree(project_path)

def execute_command(command_name, params):
    """Execute slash command with parameters"""
    # Mock command execution
    # In real implementation, would call Claude Code API
    pass

def verify_ledger_integrity(ledger_path):
    """Verify context ledger is valid"""
    with open(ledger_path) as f:
        ledger = json.load(f)

    required_keys = ["project_metadata", "team_members", "validation_plan"]
    for key in required_keys:
        assert key in ledger, f"Missing required key: {key}"

    return True
```

---

### Coverage Targets

| Test Type | Coverage Target | Rationale |
|-----------|-----------------|-----------|
| **Unit Tests** | > 80% | Core logic (file_ops, plugin modules) must be thoroughly tested |
| **Integration Tests** | 100% of commands | All 6 slash commands must be tested |
| **E2E Tests** | 100% of critical journeys | All user workflows must pass |
| **Plugin Modules** | > 85% | Framework detection, workflow extraction are core capabilities |

### Test Execution Strategy

| Trigger | Tests Run | Expected Duration | Purpose |
|---------|-----------|-------------------|---------|
| **On commit** | Unit tests only | < 1 minute | Fast feedback loop |
| **On PR** | Unit + Integration | < 5 minutes | Verify command workflows |
| **On merge to main** | All tests (including E2E) | < 30 minutes | Full validation before deployment |
| **Nightly** | All + Performance tests | < 60 minutes | Catch regressions, performance issues |
| **Weekly** | All + Large codebase tests | < 2 hours | Stress testing with 2M LOC codebases |

### CI/CD Integration

**GitHub Actions Workflow** (`.github/workflows/test.yml`)

```yaml
name: Test Suite

on: [push, pull_request]

jobs:
  unit-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      - run: pip install -r requirements-test.txt
      - run: pytest tests/unit/ -v --cov=. --cov-report=xml
      - uses: codecov/codecov-action@v3

  integration-tests:
    runs-on: ubuntu-latest
    needs: unit-tests
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
      - run: pip install -r requirements-test.txt
      - run: pytest tests/integration/ -v

  e2e-tests:
    runs-on: ubuntu-latest
    needs: integration-tests
    if: github.ref == 'refs/heads/main'
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
      - run: pip install -r requirements-test.txt
      - run: pytest tests/e2e/ -v --ignore=tests/e2e/test_performance.py
```

---

### Test Dependencies (`requirements-test.txt`)

```
pytest>=7.4.0
pytest-asyncio>=0.21.0
pytest-cov>=4.1.0
pytest-mock>=3.11.0
pytest-timeout>=2.1.0
pytest-xdist>=3.3.0        # Parallel test execution
vcrpy>=4.3.0               # Record/replay HTTP interactions
psutil>=5.9.0              # Memory profiling
hypothesis>=6.82.0         # Property-based testing
```

---

### Success Metrics

1. ✅ **Coverage**: > 80% unit, 100% integration, 100% E2E critical paths
2. ✅ **Speed**: Unit tests < 1 min, Integration < 5 min, E2E < 30 min
3. ✅ **Reliability**: < 1% flaky test rate
4. ✅ **Performance**: 2M LOC analysis < 10 minutes
5. ✅ **Determinism**: 100% reproducible results with fixed seeds
6. ✅ **Failure Handling**: All negative scenarios tested and handled gracefully

---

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

---

## Success Criteria

1. ✅ **Setup Time**: < 30 minutes from clone to first `/aigmv_init`
2. ✅ **Command Simplicity**: Each command executes in one step
3. ✅ **Code Analysis**: System map generated within 10 min for 2M LOC
4. ✅ **Framework Agnostic**: Detects LangChain, OpenAI, custom frameworks
5. ✅ **Documentation**: All commands have clear descriptions and examples
6. ✅ **Atomic Operations**: No ledger corruption under concurrent access
7. ✅ **Test Coverage**: > 80% unit test coverage, all E2E scenarios pass

---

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

---

## Risk Mitigation

| Risk | Mitigation |
|------|------------|
| Plugin fails on unsupported framework | Graceful degradation; return partial results |
| Ledger corruption from concurrent access | Atomic writes with temp file pattern |
| Commands too complex for markdown | Break into smaller commands if needed |
| Deep Code Reviewer accuracy | Include confidence scores; require human review |
| Large codebases timeout | Implement incremental analysis and caching |

---

## Future Enhancements

1. **Visual System Maps**: Generate interactive HTML visualizations from system_map.json
2. **Continuous Monitoring**: Watch `/dev_code/` for changes and re-analyze
3. **Template Customization**: Allow custom validation plan templates per team
4. **Multi-repo Support**: Extend `/aigmv_dcr` to analyze multiple repositories
5. **LLM Model Selection**: Support multiple LLM backends per command

---

## Appendix: File Checklist

### Must Create (Week 1-2)
- [ ] `.gitignore`
- [ ] `.agent_core/scripts/file_ops.py`
- [ ] `.agent_core/scripts/utils.py`
- [ ] `.claude/skills/context-ledger.md`
- [ ] `.claude/skills/validation-planning.md`
- [ ] `.claude/skills/policy-analysis.md`
- [ ] `.claude/skills/code-patterns.md`
- [ ] `.claude/skills/report-templates.md`
- [ ] `.claude/commands/aigmv_init.md`
- [ ] `.claude/commands/aigmv_sync.md`
- [ ] `.claude/commands/aigmv_report.md`

### Must Create (Week 3-4)
- [ ] `/tools/plugins/aigmv_dcr/__init__.py`
- [ ] `/tools/plugins/aigmv_dcr/analyzer.py`
- [ ] `/tools/plugins/aigmv_dcr/framework_detector.py`
- [ ] `/tools/plugins/aigmv_dcr/workflow_extractor.py`
- [ ] `/tools/plugins/aigmv_dcr/doc_aligner.py`
- [ ] `/tools/plugins/aigmv_dcr/config.yaml`
- [ ] `.claude/commands/aigmv_dcr.md`

### Must Create (Week 5)
- [ ] `.claude/commands/aigmv_generate_mvr.md`
- [ ] `.claude/commands/aigmv_generate_slides.md`

---

**End of Plan**
