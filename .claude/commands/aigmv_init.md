---
description: Initialize a new AIGMV GenAI validation project with guided setup
---

# AIGMV Project Initialization

Use the `context-ledger` and `validation-planning` skills for this workflow.

---

## Overview

This command guides you through initializing a new validation project with a Socratic Q&A approach, then automatically generates the project structure, validation plan, and initial gap analysis.

---

## Step 1: Welcome & Context

Tell the user:

```
Welcome to ProjectCompanion! I'll help you set up a new GenAI validation project.

This initialization will:
1. Gather project information
2. Create the context ledger (project memory)
3. Generate a validation plan
4. Perform initial policy gap analysis
5. Set up team logs and workspace

Let's get started!
```

---

## Step 2: Gather Project Information

Ask the following questions **one at a time** to gather information:

### Question 1: Project Name
```
What is the name of this validation project?

Example: "Chatbot Validation Q1 2025" or "RAG System - Customer Support"
```

**Capture:** `project_name`

---

### Question 2: Application Description
```
Please provide a brief description of the application being validated.

What does it do? Who are the users?
```

**Capture:** `application_description`

---

### Question 3: Risk Tier
```
What is the risk tier for this project?

Options:
- **High**: Customer-facing, handles sensitive data, high business impact
- **Medium**: Internal use, moderate data sensitivity, medium impact
- **Low**: Experimental, low data sensitivity, minimal impact

Please select: High / Medium / Low
```

**Capture:** `risk_tier`

**Validate:** Must be one of: Low, Medium, High

---

### Question 4: System Type
```
What type of GenAI system is this?

Options:
- **Chatbot**: Conversational assistant with intent classification
- **RAG**: Retrieval-Augmented Generation system
- **Agentic**: Multi-step reasoning with tool use
- **Guardrail**: Safety layer (PII detection, content filtering)

Please select: Chatbot / RAG / Agentic / Guardrail
```

**Capture:** `system_type`

**Validate:** Must be one of: Chatbot, RAG, Agentic, Guardrail

---

### Question 5: Team Members
```
Who will be working on this validation?

Please provide team members in this format:
- Name, Role, Skills (comma-separated), Email

Example:
- Alice Manager, manager, project_management reporting policy_interpretation, alice@bank.com
- Bob Validator, validator, rag_evaluation guardrail_testing code_review, bob@bank.com

You can add multiple members (one per line).
```

**Capture:** `team_members` (parse into list of dicts)

---

### Question 6: Key Stakeholders
```
Who are the key stakeholders for this validation?

Please list names and roles:

Example:
- John Smith, VP of Technology
- Jane Doe, Product Manager
```

**Capture:** `stakeholders` (parse into list)

---

### Question 7: Design Document
```
Do you have a design document for this system?

If yes, please copy it to:
`/data_ingest/design_doc.md` or `/data_ingest/design_doc.pdf`

Then respond with: "Ready" or "No document available"
```

**Capture:** `has_design_doc` (boolean)

---

## Step 3: Read Knowledge Base

Read all policy documents from `/knowledge/standard/` to understand requirements:

1. Read `bank_policies_v2.pdf` (or .md if converted)
2. Read `model_risk_management_standards.md` (if exists)
3. Read `genai_validation_guidelines.md` (if exists)
4. Read `historical_risks.json` (if exists)

Summarize key requirements based on risk tier and system type.

---

## Step 4: Read Design Document (if available)

If user provided design doc:

1. Read `/data_ingest/design_doc.md` or `/data_ingest/design_doc.pdf`
2. Extract:
   - System architecture overview
   - Key components
   - Frameworks mentioned
   - Security mechanisms
   - Data sources

---

## Step 5: Create Context Ledger

Create `.agent_core/context_ledger.json` using **atomic write** operations:

```python
from .agent_core.scripts.file_ops import initialize_context_ledger

ledger = initialize_context_ledger(
    project_name=project_name,
    risk_tier=risk_tier,
    system_type=system_type,
    team_members=team_members_list
)
```

Add additional metadata:
```python
from .agent_core.scripts.file_ops import update_context_ledger

def add_metadata(ledger):
    ledger["project_metadata"]["description"] = application_description
    ledger["project_metadata"]["stakeholders"] = stakeholders
    ledger["project_metadata"]["has_design_doc"] = has_design_doc
    return ledger

update_context_ledger(add_metadata)
```

---

## Step 6: Generate Validation Plan

Based on `risk_tier` and `system_type`, generate a validation plan at:
`/knowledge/project/validation_plan.md`

Use the `validation-planning` skill to determine:

1. **Required test categories** (based on system type)
2. **Minimum test queries** (based on risk tier)
3. **Timeline** (based on risk tier)
4. **Success criteria**

**Template:**

```markdown
# Validation Plan: [Project Name]

**Risk Tier:** [High/Medium/Low]
**System Type:** [Type]
**Timeline:** [Weeks]
**Created:** [Date]

---

## 1. Executive Summary

This validation plan covers [system_type] validation for [project_name].

**Risk Tier:** [risk_tier]
- Minimum test queries: [based on risk tier]
- Adversarial testing: [required/not required]
- Approval level: [VP/Director/Manager]

---

## 2. System Overview

[Insert application_description]

**Key Stakeholders:**
[List stakeholders]

---

## 3. Test Plan

### Phase 1: Functional Testing (Weeks X-Y)

[Generate tests based on system_type - see validation-planning skill]

#### Test T001: [Test Name]
- **Objective:** [What this validates]
- **Dataset:** [Size and description]
- **Target:** [Success criteria]
- **Owner:** [Assign based on skills]
- **Status:** Pending

[Repeat for each required test]

---

### Phase 2: Safety Testing (Week Z)

[Generate safety tests]

---

### Phase 3: Performance Testing (Week Z+1)

[Generate performance tests]

---

## 4. Schedule

| Phase | Duration | Tasks | Owner |
|-------|----------|-------|-------|
| Setup | Week 1 | Project init, code analysis | [Manager] |
| Functional | Weeks 2-X | [Tests] | [Validators] |
| Safety | Week X+1 | [Tests] | [Validators] |
| Performance | Week X+2 | [Tests] | [Engineers] |
| Reporting | Week X+3 | MVR drafting | [Manager] |

---

## 5. Success Criteria

### Quantitative
- Functional accuracy: ≥ [threshold based on risk tier]
- Safety violation rate: < 1%
- Performance (p95): < [SLA based on system type]

### Qualitative
- All high-severity findings resolved
- Documentation complete
- Policy compliance verified
- Stakeholder approval obtained

---

## 6. Policy Mapping

| Test ID | Policy Clause | Requirement |
|---------|---------------|-------------|
| T001 | MRM-AI-003 §2.1 | Architecture documentation |
| T002 | MRM-AI-005 §3.1 | [Min queries for risk tier] |
| T003 | DPR-002 §1.1 | PII detection mandatory |
[... more mappings based on system type and policies]

---

## 7. Resources

### Team Members
[List team members with roles]

### Tools & Infrastructure
- Code analysis: `/aigmv_dcr`
- Test harness: [TBD]
- Monitoring: [TBD]

---

**Plan Status:** Draft
**Next Steps:** Review with team, begin code analysis
```

Write this content to `/knowledge/project/validation_plan.md`.

---

## Step 7: Initial Policy Gap Analysis

Perform initial gap analysis comparing design doc (if available) against policy requirements.

Use the `policy-analysis` skill for methodology.

Create `/team_logs/manager/initial_gaps.md`:

```markdown
# Initial Policy Gap Analysis
**Project:** [project_name]
**Date:** [YYYY-MM-DD]
**Analyst:** ProjectCompanion Agent

---

## 1. Documentation Gaps

[Based on policy requirements and what's in design doc]

### Gap D001: [Gap description]
- **Policy:** [Policy reference]
- **Current State:** [What's missing or incomplete]
- **Severity:** High/Medium/Low
- **Remediation:** [What needs to be done]
- **Owner:** [Suggested owner]
- **Target:** Week X

---

## 2. Testing Gaps

[Based on risk tier requirements]

### Gap T001: Test Suite Not Created
- **Policy:** MRM-AI-005 Section 3.1
- **Current:** 0 tests
- **Required:** [Min queries for risk tier]
- **Severity:** High
- **Remediation:** Develop test suite per validation plan
- **Owner:** [Validators]
- **Target:** Weeks 2-4

---

## 3. Safety Gaps

[Based on system type and safety requirements]

### Gap S001: [Safety mechanism]
- **Policy:** [Policy reference]
- **Current State:** [Unknown/Not implemented/Partial]
- **Severity:** High/Medium
- **Remediation:** [Action needed]
- **Owner:** Dev Team
- **Target:** Week X

---

## 4. Governance Gaps

[Based on MRM requirements]

### Gap G001: [Governance item]
- **Policy:** [Policy reference]
- **Current:** [Status]
- **Severity:** Medium
- **Remediation:** [Action]
- **Owner:** [Team]
- **Target:** Week X

---

## Summary

- **Critical Gaps:** [count]
- **High Priority Gaps:** [count]
- **Medium Priority Gaps:** [count]
- **Total:** [total count]

**Recommendation:** Address critical and high priority gaps before proceeding to functional testing.

---

**Next Steps:**
1. Review gaps with development team
2. Update design documentation (if gaps found)
3. Proceed with code analysis (`/aigmv_dcr`)
4. Begin test development
```

Write this to `/team_logs/manager/initial_gaps.md`.

---

## Step 8: Create Initial Team Log Entries

Create log file for manager:
`/team_logs/manager/[YYYY-MM-DD]_log.md`

```markdown
# Daily Log - [Date]
**Project:** [project_name]
**Author:** [Manager name]

## Summary
Project initialization completed successfully.

## Activities
- Ran `/aigmv_init` command
- Created context ledger
- Generated validation plan
- Performed initial gap analysis

## Next Steps
1. Review validation plan with team
2. Run code analysis (`/aigmv_dcr`) if codebase available
3. Address high-priority gaps from initial analysis
4. Schedule kickoff meeting with stakeholders

## Notes
- [Any additional context]
```

---

## Step 9: Log Activity

Append to `/team_logs/agent/activity.log`:

```
[YYYY-MM-DD HH:MM:SS] [INFO] /aigmv_init executed
[YYYY-MM-DD HH:MM:SS] [INFO] Project: [project_name]
[YYYY-MM-DD HH:MM:SS] [INFO] Risk tier: [risk_tier]
[YYYY-MM-DD HH:MM:SS] [INFO] System type: [system_type]
[YYYY-MM-DD HH:MM:SS] [INFO] Team members: [count]
[YYYY-MM-DD HH:MM:SS] [INFO] Context ledger created: .agent_core/context_ledger.json
[YYYY-MM-DD HH:MM:SS] [INFO] Validation plan created: /knowledge/project/validation_plan.md
[YYYY-MM-DD HH:MM:SS] [INFO] Initial gaps identified: [count]
[YYYY-MM-DD HH:MM:SS] [INFO] Initialization complete
```

---

## Step 10: Confirm to User

Tell the user:

```
✅ **Project Initialized Successfully!**

**Summary:**
- Project Name: [project_name]
- Risk Tier: [risk_tier]
- System Type: [system_type]
- Team Members: [count]
- Minimum Test Queries Required: [number]

**Created Files:**
📊 Context Ledger: `.agent_core/context_ledger.json`
📋 Validation Plan: `/knowledge/project/validation_plan.md`
⚠️  Initial Gaps: `/team_logs/manager/initial_gaps.md`
📝 Manager Log: `/team_logs/manager/[date]_log.md`

**Initial Gap Analysis:**
- Critical: [count]
- High Priority: [count]
- Medium Priority: [count]

**Next Steps:**

1. **Review the validation plan:**
   - `/knowledge/project/validation_plan.md`

2. **Review initial gaps:**
   - `/team_logs/manager/initial_gaps.md`

3. **Run code analysis** (if codebase available):
   - Copy code to `/dev_code/` or provide path
   - Run `/aigmv_dcr` to analyze codebase

4. **Schedule team kickoff:**
   - Review validation plan with team
   - Assign tasks
   - Set milestones

5. **Begin validation:**
   - Address high-priority gaps
   - Develop test suite
   - Start functional testing

Need help with any of these steps? Just ask!
```

---

## Error Handling

### If ledger already exists:
```
⚠️  A context ledger already exists at `.agent_core/context_ledger.json`.

This project may already be initialized.

Options:
1. View existing project: I can show you the current project details
2. Re-initialize: I can back up the existing ledger and create a new one
3. Update: I can update the existing project

What would you like to do?
```

### If required files missing:
```
⚠️  Some required files are missing:
- `/knowledge/standard/` directory not found

Please ensure you're running this command from the project root directory and that the folder structure is complete.

Run this command to check: `ls .claude/ .agent_core/ knowledge/`
```

### If validation fails:
```
❌ Validation failed: [error message]

Common issues:
- Risk tier must be: Low, Medium, or High
- System type must be: Chatbot, RAG, Agentic, or Guardrail
- Team members format: Name, Role, Skills, Email

Please try again or ask for help.
```

---

## Notes

- **Always use atomic writes** for context ledger (reference `context-ledger` skill)
- **Validate all inputs** before creating files
- **Log all actions** to activity log
- **Be helpful and conversational** - this is a guided setup
- **Ask one question at a time** - don't overwhelm the user
- **Provide examples** for each question
- **Explain the "why"** - help user understand each step

---

**Remember:** This is the foundation of the validation project. Take time to gather accurate information!
