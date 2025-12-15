---
description: Generate daily progress report for validation work
---

# AIGMV Daily Report

Use the `context-ledger` skill for this workflow.

---

## Overview

This command generates a daily progress report summarizing work completed, tasks in progress, issues encountered, and next steps. The report is saved to the user's team log directory.

---

## Step 1: Determine Report Author

Ask the user who the report is for:

```
Who is this report for?

Options:
[List team members from context ledger with numbers]

1. Alice Manager (manager)
2. Bob Validator (validator)
3. Carol Engineer (engineer)

Or type a name if not listed.

Please select number or type name:
```

**Capture:** `report_author` (name and role)

If no team members in ledger:
```
⚠️  No team members found in context ledger.

Please provide your name and role:
Example: "Alice Manager, manager"
```

---

## Step 2: Determine Report Date

```
What date is this report for?

Options:
1. Today ([YYYY-MM-DD])
2. Yesterday ([YYYY-MM-DD])
3. Custom date (type date in YYYY-MM-DD format)

Default: Today

Please select:
```

**Capture:** `report_date`

**Validate:** Date format YYYY-MM-DD

---

## Step 3: Read Context

Read all relevant context:

### 3.1 Context Ledger
```python
from .agent_core.scripts.file_ops import read_context_ledger

ledger = read_context_ledger()
project_name = ledger["project_metadata"]["name"]
risk_tier = ledger["project_metadata"]["risk_tier"]
```

### 3.2 Recent Team Logs
Read recent logs from the author's directory:
- `/team_logs/[author_role]/`
- Look for logs from previous 3-5 days

### 3.3 Recent Git Activity (if available)
If in git repo, check recent commits:
```bash
git log --since="1 day ago" --author="[author_name]" --oneline
```

### 3.4 Recent Code Changes (if available)
If code files exist in `/dev_code/`, check for recent modifications:
```bash
find /dev_code -type f -mtime -1
```

### 3.5 Task Status
From context ledger, identify:
- Tasks assigned to this author
- Tasks completed today/recently
- Tasks in progress
- Tasks blocked

### 3.6 Recent Issues
From context ledger, identify:
- Issues created/updated today
- Issues assigned to author
- Issues resolved by author

---

## Step 4: Gather Information Interactively

Ask the user to provide details (offer to skip if they prefer you to auto-generate):

```
I can auto-generate the report based on recent activity, or you can provide details.

Would you like to:
1. Provide details manually (more accurate)
2. Auto-generate from recent activity (faster)

Please select: 1 / 2
```

### If Manual (Option 1):

#### Question 1: What did you accomplish today?
```
What did you accomplish today?

Please list your completed tasks or work:
- Task 1
- Task 2
- ...

(Or press Enter to skip if nothing completed)
```

**Capture:** `completed_items`

---

#### Question 2: What are you currently working on?
```
What are you currently working on?

Please list your in-progress tasks:
- Task 1
- Task 2
- ...

(Or press Enter if nothing in progress)
```

**Capture:** `in_progress_items`

---

#### Question 3: Any issues or blockers?
```
Did you encounter any issues or blockers?

Please describe:
- Issue 1
- Issue 2
- ...

(Or press Enter if no issues)
```

**Capture:** `issues_encountered`

---

#### Question 4: What are your next steps?
```
What are your next steps?

Please list planned activities:
- Next step 1
- Next step 2
- ...

(Or press Enter to auto-generate)
```

**Capture:** `next_steps`

---

#### Question 5: Any additional notes?
```
Any additional notes or context to include?

(Press Enter to skip)
```

**Capture:** `additional_notes`

---

### If Auto-Generate (Option 2):

Generate report content based on:
1. Tasks from context ledger assigned to author
2. Recent git commits (if available)
3. Recent file changes (if available)
4. Issues from context ledger involving author
5. Previous day's report (if exists)

---

## Step 5: Generate Report

Create report using this template:

```markdown
# Daily Report - [Date]
**Project:** [Project Name]
**Author:** [Author Name] ([Author Role])
**Risk Tier:** [Risk Tier]

---

## Summary

[2-3 sentence summary of the day's work]

Example:
"Continued development of RAG pipeline evaluation tests. Completed functional testing for retrieval precision and recall. Identified issue with international PII detection."

---

## Completed ✅

[List completed tasks/activities]

- **[Task/Activity 1]**
  - Details/outcome
  - Related: [Task ID from schedule if applicable]

- **[Task/Activity 2]**
  - Details/outcome

[If nothing completed:]
No tasks completed today. Focus was on [in-progress activity].

---

## In Progress 🔄

[List ongoing tasks]

- **[Task 1]**
  - Current status
  - Progress: [X%] or [description]
  - Estimated completion: [Date]

- **[Task 2]**
  - Current status

[If nothing in progress:]
No active tasks. Ready to start next task from validation plan.

---

## Issues / Blockers 🚧

[List issues encountered]

- **[Issue 1]**
  - Description
  - Impact: [High/Medium/Low]
  - Status: [Open/Investigating/Resolved]
  - Action needed: [What needs to happen]

- **[Issue 2]**
  - Description
  - Impact
  - Status

[If no issues:]
No blockers encountered.

---

## Next Steps ⏭️

[List planned next steps]

1. **[Next Step 1]**
   - Description
   - Target: [Date or timeframe]

2. **[Next Step 2]**
   - Description
   - Target

3. **[Next Step 3]**
   - Description

[Auto-generate based on validation plan if user didn't provide]

---

## Metrics / Data 📊

[If applicable - include relevant metrics]

**Tests Executed:** [count]
**Tests Passed:** [count] ([percentage]%)
**Issues Found:** [count]
**Code Files Modified:** [count]
**Lines of Code:** [added/removed]

[Skip this section if no metrics available]

---

## Notes 📝

[Additional context, observations, or important information]

[User-provided notes or auto-generated context]

Examples:
- "Meeting scheduled with dev team for tomorrow to discuss F002"
- "Waiting on design doc update from product team"
- "Performance testing delayed due to infrastructure issues"

[If no additional notes:]
None.

---

## Related References 🔗

[Links to relevant files, commits, or documents]

- Validation Plan: `/knowledge/project/validation_plan.md`
- Context Ledger: `.agent_core/context_ledger.json`
- [If git commits:] Recent commits: `git log --oneline -5`
- [If issues:] Related issues: [Issue IDs]

---

**Report End**
```

---

## Step 6: Write Report to File

Save report to:
`/team_logs/[author_role]/[YYYY-MM-DD]_log.md`

Example: `/team_logs/validator/2025-01-15_log.md`

If file already exists:
```
⚠️  A report already exists for [date].

Options:
1. Overwrite existing report
2. Append to existing report
3. Create new report with timestamp suffix (e.g., 2025-01-15_log_v2.md)
4. Cancel

Please select: 1 / 2 / 3 / 4
```

---

## Step 7: Update Context Ledger

Update context ledger with report metadata:

```python
from .agent_core.scripts.file_ops import update_context_ledger

def add_report_entry(ledger):
    if "daily_reports" not in ledger:
        ledger["daily_reports"] = []

    ledger["daily_reports"].append({
        "date": report_date,
        "author": report_author,
        "completed_count": len(completed_items),
        "issues_count": len(issues_encountered),
        "file_path": report_file_path
    })

    # Keep only last 30 reports
    if len(ledger["daily_reports"]) > 30:
        ledger["daily_reports"] = ledger["daily_reports"][-30:]

    return ledger

update_context_ledger(add_report_entry)
```

---

## Step 8: Update Task Status (Optional)

If user completed tasks that are tracked in validation plan:

```
I noticed you completed tasks that are in the validation plan:
- [Task ID]: [Task Name]

Would you like me to update their status in the context ledger?

Yes / No
```

If yes:
```python
def update_task_status(ledger):
    for task_id in completed_task_ids:
        for task in ledger["validation_plan"]["tests"]:
            if task["id"] == task_id:
                task["status"] = "completed"
                task["completed_date"] = report_date
    return ledger

update_context_ledger(update_task_status)
```

---

## Step 9: Log Activity

Append to `/team_logs/agent/activity.log`:

```
[YYYY-MM-DD HH:MM:SS] [INFO] /aigmv_report executed
[YYYY-MM-DD HH:MM:SS] [INFO] Report author: [author_name]
[YYYY-MM-DD HH:MM:SS] [INFO] Report date: [date]
[YYYY-MM-DD HH:MM:SS] [INFO] Completed items: [count]
[YYYY-MM-DD HH:MM:SS] [INFO] Issues encountered: [count]
[YYYY-MM-DD HH:MM:SS] [INFO] Report saved: [file_path]
[YYYY-MM-DD HH:MM:SS] [INFO] Context ledger updated
```

---

## Step 10: Confirm to User

Tell the user:

```
✅ **Daily Report Generated Successfully!**

**Report Details:**
📅 Date: [YYYY-MM-DD]
👤 Author: [Author Name] ([Role])
📁 Saved to: [file_path]

**Summary:**
✅ Completed: [count] tasks/activities
🔄 In Progress: [count] tasks
🚧 Issues: [count]
⏭️  Next Steps: [count] planned

[If issues > 0:]
⚠️  **Attention:** [count] issues reported
- [Issue 1 brief]
- [Issue 2 brief]

[If blockers found:]
🚨 **Blockers Detected:** Please address these issues

[If completed tasks were updated:]
✅ Task status updated in context ledger:
- [Task ID]: marked as completed

**Next Steps:**
1. Review the report: [file_path]
2. Share with team if needed
3. Address any blockers
4. Plan tomorrow's work

**Quick Actions:**
- Generate status email: I can draft a summary for stakeholders
- Update validation plan: I can update task statuses
- View team progress: I can show overall team progress

Need help with anything? Just ask!
```

---

## Step 11: Offer Additional Actions

### Action 1: View Team Progress
```
Would you like to see overall team progress?

This will show:
- All team members' recent reports
- Overall project completion
- Team-wide issues and blockers

Yes / No
```

If yes, generate team summary by reading all recent reports from `/team_logs/`.

---

### Action 2: Generate Status Email
```
Would you like me to draft a status email for stakeholders?

This will include:
- Your accomplishments
- Current blockers
- Next steps

Yes / No
```

If yes, create email draft at `/team_logs/[role]/status_email_[date].md`.

---

## Error Handling

### If context ledger not found:
```
❌ Context ledger not found.

Please initialize the project first:
Run: /aigmv_init

This command requires an initialized project.
```

### If team logs directory doesn't exist:
```
⚠️  Team log directory not found: /team_logs/[role]/

Creating directory...

✅ Directory created. Proceeding with report generation.
```

### If report generation fails:
```
❌ Failed to generate report: [error]

Common issues:
- File permissions
- Disk space
- Invalid date format

Please check and try again.
```

---

## Best Practices

1. **Daily habit** - Generate reports at end of each day
2. **Be specific** - Include details about completed work
3. **Document blockers** - Report issues immediately
4. **Update tasks** - Keep validation plan status current
5. **Add metrics** - Include quantitative data when available
6. **Note decisions** - Document important decisions or discussions
7. **Link references** - Reference related issues, commits, files

---

## Report Quality Tips

**Good Report Example:**
```markdown
## Completed ✅

- **T002: RAG Pipeline Analysis**
  - Completed retrieval precision testing (500 queries)
  - Results: 92% precision, 87% recall (targets: 90%/85%)
  - Documented findings in test log
  - Related: Test T002 in validation plan
```

**Poor Report Example:**
```markdown
## Completed ✅
- Did testing
- Fixed some issues
```

**Improvement:**
- Be specific about what was tested
- Include quantitative results
- Reference relevant documents/tasks
- Explain outcomes and decisions

---

## Integration Points

This command integrates with:
- **Context Ledger**: Stores report metadata
- **Validation Plan**: Can update task statuses
- **Team Logs**: Stores historical reports
- **Notebook UI**: Displays recent reports in activity feed
- **MVR Generation**: Pulls from daily reports for evidence

---

**Remember:** Consistent, detailed daily reports create a valuable audit trail!
