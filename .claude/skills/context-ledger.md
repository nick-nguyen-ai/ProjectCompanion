---
description: How to read and write context_ledger.json safely with atomic operations
---

# Context Ledger Operations Guide

## Overview

The **context ledger** (`.agent_core/context_ledger.json`) is the single source of truth for all project state. It must be updated atomically to prevent corruption.

## Location

```
.agent_core/context_ledger.json
```

## Atomic Write Pattern (CRITICAL)

**ALWAYS use this pattern** to prevent corruption:

1. Read current file
2. Modify in memory
3. Write to `.agent_core/context_ledger.json.tmp`
4. Rename `.tmp` to final file (atomic operation)

**Never write directly** to the ledger file without using atomic writes!

## Schema

```json
{
  "project_metadata": {
    "name": "string",
    "risk_tier": "Low|Medium|High",
    "system_type": "Chatbot|RAG|Agentic|Guardrail",
    "template_version": "2.0",
    "created_at": "ISO timestamp",
    "updated_at": "ISO timestamp"
  },
  "team_members": [
    {
      "name": "string",
      "role": "manager|validator|engineer",
      "skills": ["skill1", "skill2"],
      "email": "string"
    }
  ],
  "validation_plan": {
    "phases": [],
    "tests": []
  },
  "system_map": {
    "frameworks": [],
    "nodes": [],
    "edges": []
  },
  "findings": [
    {
      "id": "string",
      "description": "string",
      "severity": "Low|Medium|High",
      "status": "Open|Resolved"
    }
  ],
  "reports": {
    "mvr_status": "Draft|InReview|Approved",
    "slides_status": "Draft|InReview|Approved"
  }
}
```

## Reading the Ledger

```python
# Using file_ops.py
from .agent_core.scripts.file_ops import read_context_ledger

ledger = read_context_ledger()
project_name = ledger["project_metadata"]["name"]
```

## Updating the Ledger

```python
# Using file_ops.py (RECOMMENDED)
from .agent_core.scripts.file_ops import update_context_ledger

def my_update(ledger):
    # Modify ledger
    ledger["project_metadata"]["name"] = "New Name"
    return ledger

updated_ledger = update_context_ledger(my_update)
```

## Update Rules

1. **Always preserve existing data** when adding new fields
2. **Update `updated_at` timestamp** on every write (automatic with file_ops.py)
3. **Validate schema** before writing (automatic with file_ops.py)
4. **Never delete fields** without explicit user request
5. **Log all updates** to `/team_logs/agent/activity.log`

## Common Operations

### Add Team Member

```python
from .agent_core.scripts.file_ops import add_team_member

member = {
    "name": "Alice Manager",
    "role": "manager",
    "skills": ["project_management", "reporting"],
    "email": "alice@bank.com"
}

add_team_member(member)
```

### Add Finding

```python
from .agent_core.scripts.file_ops import add_finding

finding = {
    "id": "I001",
    "description": "Missing PII detection",
    "severity": "High",
    "status": "Open",
    "owner": "Bob Validator",
    "opened_date": "2025-01-10"
}

add_finding(finding)
```

### Update Report Status

```python
from .agent_core.scripts.file_ops import update_report_status

# Update MVR status
update_report_status("mvr", "Draft")

# Update slides status
update_report_status("slides", "InReview")
```

## Thread Safety

The `file_ops.py` module uses thread locks to ensure atomic operations. Multiple commands can safely update the ledger concurrently.

## Backup

Before major operations, consider backing up the ledger:

```python
from .agent_core.scripts.file_ops import backup_ledger

backup_path = backup_ledger()
print(f"Backup created at: {backup_path}")
```

## Error Handling

If ledger is corrupted or missing:

1. Check for backups in `.agent_core/backups/`
2. If no backup, re-initialize with `/aigmv_init`
3. Log the error to `/team_logs/agent/activity.log`

## Examples

### Initialize New Ledger

```python
from .agent_core.scripts.file_ops import initialize_context_ledger

ledger = initialize_context_ledger(
    project_name="Chatbot Validation Q1 2025",
    risk_tier="High",
    system_type="Chatbot",
    team_members=[
        {"name": "Alice Manager", "role": "manager"},
        {"name": "Bob Validator", "role": "validator"}
    ]
)
```

### Read Specific Section

```python
from .agent_core.scripts.file_ops import read_context_ledger

ledger = read_context_ledger()

# Get project metadata
project_metadata = ledger["project_metadata"]
print(f"Project: {project_metadata['name']}")
print(f"Risk tier: {project_metadata['risk_tier']}")

# Get team members
for member in ledger["team_members"]:
    print(f"- {member['name']} ({member['role']})")
```

### Complex Update

```python
from .agent_core.scripts.file_ops import update_context_ledger

def add_test_results(ledger):
    # Add test to validation plan
    ledger["validation_plan"]["tests"].append({
        "id": "T001",
        "name": "Retrieval Quality Test",
        "status": "completed",
        "results": {
            "precision": 0.85,
            "recall": 0.92
        }
    })

    # Add finding if test failed
    if ledger["validation_plan"]["tests"][-1]["results"]["precision"] < 0.90:
        ledger["findings"].append({
            "id": f"F{len(ledger['findings']) + 1:03d}",
            "description": "Retrieval precision below threshold",
            "severity": "Medium",
            "status": "Open"
        })

    return ledger

updated_ledger = update_context_ledger(add_test_results)
```

## Best Practices

1. ✅ **Always use file_ops.py** for ledger operations
2. ✅ **Read before write** to preserve existing data
3. ✅ **Validate after update** (automatic with file_ops.py)
4. ✅ **Log all significant changes** to activity log
5. ✅ **Backup before major operations** (e.g., bulk updates)
6. ❌ **Never edit ledger manually** in text editor during workflows
7. ❌ **Never write partial updates** that leave ledger in invalid state
8. ❌ **Never assume ledger structure** - always validate schema

## Troubleshooting

### "ValidationError: Missing required key"
- Ledger schema is incomplete
- Re-initialize or restore from backup

### "Permission denied" on Windows
- File may be locked by another process
- Retry after a brief delay
- Check for zombie processes

### Concurrent write conflicts
- file_ops.py handles this automatically with locks
- If still seeing issues, check for processes bypassing file_ops.py

## Integration with Commands

All slash commands should:

1. Read ledger at start (to get context)
2. Perform their operation
3. Update ledger with results (atomic write)
4. Log activity

Example command pattern:

```markdown
## Step 1: Read Context
Read the context ledger to understand current project state.

## Step 2: Perform Operation
[Do the work]

## Step 3: Update Ledger
Update the context ledger atomically with new information.

## Step 4: Log Activity
Append to `/team_logs/agent/activity.log`.
```

---

**Remember:** The context ledger is the project's memory. Treat it with care!
