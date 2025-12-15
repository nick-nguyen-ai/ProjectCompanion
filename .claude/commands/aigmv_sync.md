---
description: Sync project status from schedule and issue tracker files
---

# AIGMV Status Sync

Use the `context-ledger` skill for this workflow.

---

## Overview

This command synchronizes project status by reading schedule and issue tracker files (typically from shared drives) and updating the context ledger with latest task statuses, deadlines, and issues.

---

## Step 1: Verify Input Files

Check for these files in `/data_ingest/`:

1. **Schedule file:**
   - `Master_Schedule.xlsx` OR
   - `Master_Schedule.csv`

2. **Issue tracker file:**
   - `Issue_Log.csv` OR
   - `Issue_Log.xlsx`

If files are missing, tell the user:

```
⚠️  Required files not found in `/data_ingest/`:

Expected files:
- Master_Schedule.csv or Master_Schedule.xlsx
- Issue_Log.csv or Issue_Log.xlsx

Please copy these files from your shared drive to `/data_ingest/` and run this command again.

Example:
1. Open your shared drive (OneDrive, SharePoint, etc.)
2. Download latest Master_Schedule.xlsx and Issue_Log.csv
3. Copy them to: /data_ingest/
4. Run: /aigmv_sync

Need help? I can guide you through the file locations.
```

Stop execution and wait for user to provide files.

---

## Step 2: Read Context Ledger

Read the current context ledger to get baseline:

```python
from .agent_core.scripts.file_ops import read_context_ledger

ledger = read_context_ledger()
project_name = ledger["project_metadata"]["name"]
```

If ledger doesn't exist:

```
❌ Context ledger not found.

Please initialize the project first:
Run: /aigmv_init

This will set up the project structure before you can sync status.
```

Stop execution.

---

## Step 3: Parse Schedule File

Read the schedule file and extract task information.

### Expected CSV Format:
```csv
Task ID,Task Name,Owner,Status,Due Date,Priority
T001,Initial Validation Plan,Alice Manager,In Progress,2025-01-15,High
T002,RAG Pipeline Analysis,Bob Validator,Not Started,2025-01-20,High
T003,Guardrail Testing,Bob Validator,Not Started,2025-01-25,Medium
```

### Expected Columns:
- **Task ID** (required): Unique task identifier
- **Task Name** (required): Task description
- **Owner** (required): Person responsible
- **Status** (required): Current status
- **Due Date** (optional): Target completion date
- **Priority** (optional): High/Medium/Low

### Parse Logic:

For each row:
1. Extract task data
2. Normalize status values:
   - "In Progress", "In-Progress", "Active" → `in_progress`
   - "Not Started", "Pending", "To Do" → `not_started`
   - "Complete", "Completed", "Done" → `completed`
   - "Blocked", "On Hold" → `blocked`
3. Store in task list

If parsing fails:

```
❌ Failed to parse schedule file: [error details]

Common issues:
- Missing required columns (Task ID, Task Name, Owner, Status)
- Incorrect CSV format
- File encoding issues

Please check the file format and try again.
```

---

## Step 4: Parse Issue Log

Read the issue log file and extract issues.

### Expected CSV Format:
```csv
Issue ID,Description,Severity,Status,Owner,Opened Date,Resolved Date
I001,Missing PII detection in RAG pipeline,High,Open,Bob Validator,2025-01-10,
I002,Guardrail timeout too short,Medium,Open,Carol Engineer,2025-01-12,
I003,Documentation incomplete,Low,Resolved,Alice Manager,2025-01-08,2025-01-14
```

### Expected Columns:
- **Issue ID** (required): Unique issue identifier
- **Description** (required): Issue description
- **Severity** (required): High/Medium/Low
- **Status** (required): Open/Resolved/Closed
- **Owner** (optional): Person responsible
- **Opened Date** (optional): When issue was opened
- **Resolved Date** (optional): When issue was resolved

### Parse Logic:

For each row:
1. Extract issue data
2. Normalize severity and status
3. Store in issue list

---

## Step 5: Compare with Current State

Compare parsed data with current context ledger:

### New Tasks
Tasks in schedule file but not in ledger

### Updated Tasks
Tasks with changed status, owner, or due date

### Removed Tasks
Tasks in ledger but not in schedule file (flag as potential error)

### New Issues
Issues in issue log but not in ledger

### Updated Issues
Issues with changed status, severity, or owner

### Resolved Issues
Issues that changed from Open to Resolved

---

## Step 6: Update Context Ledger

Update the context ledger **atomically** with new information:

```python
from .agent_core.scripts.file_ops import update_context_ledger

def sync_update(ledger):
    # Update validation plan with tasks
    ledger["validation_plan"]["tests"] = parsed_tasks

    # Update findings with issues
    ledger["findings"] = parsed_issues

    # Add sync metadata
    if "sync_history" not in ledger:
        ledger["sync_history"] = []

    ledger["sync_history"].append({
        "timestamp": current_timestamp(),
        "tasks_added": new_tasks_count,
        "tasks_updated": updated_tasks_count,
        "issues_added": new_issues_count,
        "issues_updated": updated_issues_count
    })

    return ledger

updated_ledger = update_context_ledger(sync_update)
```

---

## Step 7: Generate Sync Summary

Create a summary of changes:

```python
summary = {
    "timestamp": current_timestamp(),
    "schedule_file": "Master_Schedule.csv",
    "issue_file": "Issue_Log.csv",
    "tasks": {
        "total": len(parsed_tasks),
        "new": new_tasks_count,
        "updated": updated_tasks_count,
        "completed": completed_tasks_count,
        "by_status": {
            "not_started": count_by_status("not_started"),
            "in_progress": count_by_status("in_progress"),
            "completed": count_by_status("completed"),
            "blocked": count_by_status("blocked")
        }
    },
    "issues": {
        "total": len(parsed_issues),
        "new": new_issues_count,
        "updated": updated_issues_count,
        "resolved": resolved_issues_count,
        "by_severity": {
            "high": count_by_severity("High"),
            "medium": count_by_severity("Medium"),
            "low": count_by_severity("Low")
        },
        "by_status": {
            "open": count_by_status("Open"),
            "resolved": count_by_status("Resolved")
        }
    }
}
```

Export summary to `/data_ingest/sync_summary.json`:

```python
import json
from pathlib import Path

summary_path = Path("data_ingest/sync_summary.json")
with open(summary_path, 'w') as f:
    json.dump(summary, f, indent=2)
```

---

## Step 8: Identify Action Items

Analyze synced data for action items:

### High Priority Issues
Issues with severity "High" and status "Open"

### Overdue Tasks
Tasks with due date < today and status != "completed"

### Blocked Tasks
Tasks with status "blocked"

### New Critical Findings
Issues opened in last 7 days with severity "High"

Generate action item list.

---

## Step 9: Log Activity

Append to `/team_logs/agent/activity.log`:

```
[YYYY-MM-DD HH:MM:SS] [INFO] /aigmv_sync executed
[YYYY-MM-DD HH:MM:SS] [INFO] Schedule file: Master_Schedule.csv
[YYYY-MM-DD HH:MM:SS] [INFO] Issue file: Issue_Log.csv
[YYYY-MM-DD HH:MM:SS] [INFO] Tasks synced: [total] ([new] new, [updated] updated)
[YYYY-MM-DD HH:MM:SS] [INFO] Issues synced: [total] ([new] new, [updated] updated)
[YYYY-MM-DD HH:MM:SS] [INFO] Context ledger updated
[YYYY-MM-DD HH:MM:SS] [INFO] Sync summary exported: data_ingest/sync_summary.json
[YYYY-MM-DD HH:MM:SS] [INFO] High priority issues: [count]
[YYYY-MM-DD HH:MM:SS] [INFO] Overdue tasks: [count]
[YYYY-MM-DD HH:MM:SS] [INFO] Sync complete
```

---

## Step 10: Report to User

Tell the user:

```
✅ **Status Sync Complete!**

**Summary:**
📊 Schedule File: Master_Schedule.csv
🐛 Issue File: Issue_Log.csv
🕐 Sync Time: [timestamp]

**Tasks:**
- Total: [total]
- New: [new]
- Updated: [updated]
- Completed: [completed]

**Status Breakdown:**
- 🔵 Not Started: [count]
- 🟡 In Progress: [count]
- ✅ Completed: [count]
- 🔴 Blocked: [count]

**Issues:**
- Total: [total]
- New: [new]
- Updated: [updated]
- Resolved: [resolved]

**Severity Breakdown:**
- 🔴 High: [count]
- 🟡 Medium: [count]
- 🟢 Low: [count]

**Open Issues:** [open count]
**Resolved Issues:** [resolved count]

---

⚠️  **Action Items:**

[If high priority issues exist:]
**High Priority Issues:**
1. [Issue ID]: [Description] - Owner: [Owner]
2. [Issue ID]: [Description] - Owner: [Owner]
[... up to 5]

[If overdue tasks exist:]
**Overdue Tasks:**
1. [Task ID]: [Task Name] - Due: [Date] - Owner: [Owner]
2. [Task ID]: [Task Name] - Due: [Date] - Owner: [Owner]
[... up to 5]

[If blocked tasks exist:]
**Blocked Tasks:**
1. [Task ID]: [Task Name] - Owner: [Owner]
2. [Task ID]: [Task Name] - Owner: [Owner]

---

📈 **Progress:**
- Completion Rate: [completed / total]%
- On Track: [tasks due after today and status = in_progress]
- At Risk: [overdue + blocked count]

---

**Files Updated:**
- Context Ledger: `.agent_core/context_ledger.json`
- Sync Summary: `data_ingest/sync_summary.json`

**Next Steps:**
1. Review high priority issues
2. Address overdue tasks
3. Unblock blocked tasks
4. Update team on progress

Need help with any of these? Just ask!
```

---

## Step 11: Optional - Generate Status Email Draft

If there are significant updates, offer to draft a status email:

```
Would you like me to draft a status update email for stakeholders?

This will include:
- Progress summary
- Key accomplishments
- High priority issues
- Next steps

Reply: Yes / No
```

If yes, create draft at `/team_logs/manager/status_email_draft.md`:

```markdown
# Status Update Email Draft
**Date:** [YYYY-MM-DD]
**To:** [Stakeholders from context ledger]
**Subject:** [Project Name] - Status Update [Date]

---

Hi Team,

Here's the latest status update for [Project Name].

## Progress Summary

We've completed [X] out of [Y] validation tasks ([Z]% complete).

**Completed This Week:**
- [Task 1]
- [Task 2]

**In Progress:**
- [Task 3]
- [Task 4]

## Key Issues

**High Priority:**
1. [Issue ID]: [Description]
   - Owner: [Owner]
   - Status: Open
   - Action: [Recommended action]

**Medium Priority:**
[List if any]

## Next Steps

1. [Next step 1]
2. [Next step 2]
3. [Next step 3]

**Target Completion:** [Estimated date based on remaining tasks]

Please let me know if you have any questions or concerns.

Best regards,
[Your name]
```

---

## Error Handling

### If CSV parsing fails:
```
❌ Error parsing CSV file: [error]

Troubleshooting:
1. Check file format (CSV with headers)
2. Verify column names match expected format
3. Check for special characters or encoding issues
4. Try opening file in Excel and re-saving as CSV (UTF-8)

Expected format:
Task ID,Task Name,Owner,Status,Due Date,Priority
T001,Example Task,John Doe,In Progress,2025-01-15,High

Need help debugging? I can show you the file structure I'm expecting.
```

### If duplicate task IDs found:
```
⚠️  Warning: Duplicate task IDs found:
- T001 appears 2 times
- T005 appears 2 times

Action: Using the first occurrence of each. Please fix duplicates in schedule file.
```

### If no changes detected:
```
✅ Status sync complete - No changes detected.

The schedule and issue files match the current context ledger.

Last sync: [timestamp]
Tasks: [count]
Issues: [count]

Everything is up to date!
```

### If context ledger is locked:
```
⚠️  Context ledger is temporarily locked by another process.

Retrying in 2 seconds...

[Retry up to 3 times, then:]

❌ Unable to update context ledger after 3 retries.

Please try again in a moment. If the issue persists, check for:
- Other commands running
- File permissions
- Disk space

```

---

## Best Practices

1. **Sync regularly** - Run daily or when schedule is updated
2. **Check action items** - Always review high priority issues after sync
3. **Validate data** - Ensure schedule file is up to date before syncing
4. **Keep backups** - Context ledger is backed up automatically on write
5. **Log sync times** - Track when syncs happen for audit trail
6. **Communicate issues** - Alert team to high priority issues immediately

---

## Integration Points

This command integrates with:
- **Notebook UI**: Reads `sync_summary.json` to display status dashboard
- **Daily Reports** (`/aigmv_report`): Uses synced task data
- **MVR Generation** (`/aigmv_generate_mvr`): References synced issues and tasks

---

**Remember:** Keep your schedule and issue files up to date for accurate sync!
