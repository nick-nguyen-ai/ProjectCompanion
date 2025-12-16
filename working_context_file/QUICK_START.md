# ProjectCompanion Quick Start Guide

**Version:** 2.0 (Simplified Architecture)
**Status:** Phase 1 Complete - Ready to Use! ✅

---

## 🚀 Getting Started (5 minutes)

### Prerequisites
- Claude Code installed
- Project cloned to local machine
- Terminal/command line access

### Quick Setup
```bash
# 1. Navigate to project directory
cd D:\Project\ProjectCompanion

# 2. Open in Claude Code
# (Open Claude Code and point to this directory)

# 3. Verify structure
ls .claude/ .agent_core/ knowledge/
```

---

## 📝 Available Commands

### 1. `/aigmv_init` - Initialize Project
**When to use:** Starting a new GenAI validation project

**What it does:**
- Guided Q&A to gather project info
- Creates context ledger (project memory)
- Generates validation plan
- Identifies initial policy gaps
- Sets up team workspace

**Example:**
```
You: /aigmv_init
Agent: Welcome! Let's set up your validation project.
Agent: What is the name of this validation project?
You: RAG Chatbot Validation Q1 2025
...
```

**Time:** ~10 minutes (interactive)

**Output:**
- `.agent_core/context_ledger.json`
- `/knowledge/project/validation_plan.md`
- `/team_logs/manager/initial_gaps.md`

---

### 2. `/aigmv_sync` - Sync Project Status
**When to use:** After updating schedule or issue tracker files

**What it does:**
- Reads Master_Schedule.csv and Issue_Log.csv
- Updates context ledger with latest tasks/issues
- Identifies action items (overdue, blocked, high priority)
- Generates sync summary

**Prerequisites:**
1. Copy files to `/data_ingest/`:
   - `Master_Schedule.csv`
   - `Issue_Log.csv`

**Example:**
```
You: /aigmv_sync
Agent: ✅ Status Sync Complete!
Agent: Tasks: 15 total (3 new, 2 updated, 1 completed)
Agent: Issues: 4 total (1 new, 1 resolved)
...
```

**Time:** ~1 minute

**Output:**
- Updated `.agent_core/context_ledger.json`
- `/data_ingest/sync_summary.json`

---

### 3. `/aigmv_report` - Generate Daily Report
**When to use:** End of each workday

**What it does:**
- Creates daily progress report
- Tracks completed tasks
- Documents issues/blockers
- Plans next steps
- Updates context ledger

**Example:**
```
You: /aigmv_report
Agent: Who is this report for?
You: Bob Validator
Agent: What did you accomplish today?
You: Completed RAG precision testing, found 2 issues
...
```

**Time:** ~5 minutes (interactive) or ~1 minute (auto-generate)

**Output:**
- `/team_logs/validator/2025-01-15_log.md`
- Updated context ledger with report metadata

---

## 📚 Available Skills (Knowledge Base)

Skills provide rich guidance that commands reference. You can also reference them directly.

### 1. `context-ledger` - Ledger Operations
**Use for:** Understanding how to safely read/write context_ledger.json
**Key topics:** Atomic writes, schema, common operations

### 2. `validation-planning` - Validation Templates
**Use for:** Creating validation plans based on risk tier and system type
**Key topics:** Test requirements, timelines, success criteria

### 3. `policy-analysis` - Gap Analysis
**Use for:** Identifying policy compliance gaps
**Key topics:** Gap identification, severity rating, remediation

### 4. `code-patterns` - Framework Detection
**Use for:** Recognizing GenAI frameworks in code
**Key topics:** LangChain, OpenAI, RAG patterns, agentic workflows

### 5. `report-templates` - MVR & Slides
**Use for:** Creating Model Validation Reports and stakeholder decks
**Key topics:** Report structure, evidence requirements, examples

---

## 🎯 Common Workflows

### Workflow 1: New Project Setup
```
1. /aigmv_init
   - Answer questions about project
   - Review generated validation plan
   - Check initial gaps

2. Copy codebase to /dev_code/ (if available)

3. [Phase 2] Run /aigmv_dcr to analyze code

4. Review validation plan with team

5. Begin validation work
```

**Time:** ~30 minutes

---

### Workflow 2: Daily Work Routine
```
Morning:
1. Check /team_logs/manager/[yesterday]_log.md
2. Review validation plan: /knowledge/project/validation_plan.md
3. Plan today's tasks

During Day:
4. Work on validation tasks
5. Document findings as you go

End of Day:
6. /aigmv_report - Generate daily report
7. Update schedule files (if changes)
8. /aigmv_sync - Sync latest status
```

**Time:** Reports ~5 min/day, Sync ~1 min

---

### Workflow 3: Weekly Status Update
```
1. /aigmv_sync - Get latest status

2. Review sync summary:
   - Action items
   - Overdue tasks
   - High priority issues

3. [Optional] Generate status email:
   - Agent can draft based on reports

4. Team meeting:
   - Present progress
   - Address blockers
   - Adjust plan if needed
```

**Time:** ~15 minutes

---

## 📂 Key Files & Locations

### Context & State
- **Context Ledger:** `.agent_core/context_ledger.json` (single source of truth)
- **Configuration:** `.agent_core/config.yaml`
- **Activity Log:** `/team_logs/agent/activity.log`

### Knowledge Base
- **Standard Policies:** `/knowledge/standard/` (template-provided)
- **Project Docs:** `/knowledge/project/` (generated + curated)
- **Reports:** `/knowledge/reports/` (generated outputs)

### Work Areas
- **Team Logs:** `/team_logs/[role]/` (individual workspaces)
- **Data Ingest:** `/data_ingest/` (temporary cache for CSVs, etc.)
- **Code:** `/dev_code/` (application code to validate)

### Commands & Skills
- **Commands:** `.claude/commands/` (slash command definitions)
- **Skills:** `.claude/skills/` (domain knowledge)

---

## 🔍 Troubleshooting

### Issue: "Context ledger not found"
**Solution:** Run `/aigmv_init` to initialize the project

### Issue: "Required files not found in /data_ingest/"
**Solution:** Copy Master_Schedule.csv and Issue_Log.csv to `/data_ingest/`

### Issue: "Permission denied"
**Solution:** Check file permissions, ensure you have write access

### Issue: "Command not found"
**Solution:** Ensure you're in the project root directory, verify `.claude/commands/` exists

### Issue: "Invalid date format"
**Solution:** Use YYYY-MM-DD format (e.g., 2025-01-15)

---

## 💡 Tips & Best Practices

### For Managers
✅ Run `/aigmv_init` carefully - it sets the foundation
✅ Review generated validation plan and customize as needed
✅ Sync status daily to keep ledger current
✅ Use gap analysis to prioritize work
✅ Keep schedule and issue files up to date

### For Validators
✅ Generate daily reports consistently - creates audit trail
✅ Document findings with evidence and metrics
✅ Reference policy clauses in all findings
✅ Use report templates as guides
✅ Update task status when completing work

### For Engineers
✅ Keep code in `/dev_code/` organized
✅ Run `/aigmv_dcr` after code changes (Phase 2)
✅ Document design decisions in reports
✅ Link code changes to validation tasks
✅ Use atomic operations for ledger updates

---

## 📖 Learning Path

### Day 1: Setup
1. Read this Quick Start
2. Run `/aigmv_init` with sample project
3. Explore generated files
4. Review validation plan

### Day 2-3: Daily Workflow
1. Practice `/aigmv_report`
2. Create test schedule CSV
3. Run `/aigmv_sync`
4. Review sync results

### Week 1: Deep Dive
1. Read all 5 skills
2. Understand context ledger schema
3. Customize validation plan
4. Integrate with team processes

### Week 2+: Advanced
1. [Phase 2] Use `/aigmv_dcr` for code analysis
2. Generate MVR reports
3. Create slide decks
4. Refine workflows

---

## 🆘 Getting Help

### Documentation
- **Implementation Plan:** `01_ProjectCompanion_plan_Claude.md`
- **Implementation Status:** `IMPLEMENTATION_STATUS.md`
- **Skills:** `.claude/skills/*.md`
- **Commands:** `.claude/commands/*.md`

### Ask Claude
Just ask! Examples:
- "How do I update the context ledger?"
- "Show me an example validation plan for a RAG system"
- "What tests are required for High Risk projects?"
- "How do I fix this error: [error message]"

### Check Logs
- Activity log: `/team_logs/agent/activity.log`
- Recent reports: `/team_logs/[role]/[date]_log.md`

---

## 🎯 Success Indicators

### You're doing it right if:
✅ Context ledger updates successfully
✅ Daily reports are generated consistently
✅ Validation plan aligns with risk tier
✅ Gap analysis identifies real issues
✅ Team logs create clear audit trail
✅ Status syncs complete without errors

### Watch out for:
⚠️  Context ledger corruption (use atomic operations!)
⚠️  Missing evidence in reports
⚠️  Stale schedule/issue files
⚠️  Undocumented decisions or findings
⚠️  Skipped daily reports

---

## 🚀 Next Steps

### Immediate (Phase 1 Complete)
✅ Start using `/aigmv_init`, `/aigmv_sync`, `/aigmv_report`
✅ Customize validation plans for your projects
✅ Build daily reporting habit

### Coming Soon (Phase 2)
⏳ `/aigmv_dcr` - Deep Code Reviewer plugin
⏳ `/aigmv_generate_mvr` - Automated MVR generation
⏳ `/aigmv_generate_slides` - Stakeholder decks

### Future (Phase 4)
⏳ Notebook UI - Visual project dashboard
⏳ Real-time collaboration
⏳ Advanced analytics

---

**🎉 You're ready to go! Start with `/aigmv_init` and let the agent guide you.**

Questions? Just ask: "How do I [task]?" or "Show me an example of [thing]"
