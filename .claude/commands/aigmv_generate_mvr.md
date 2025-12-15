---
description: Generate Model Validation Report (MVR) from project data
---

# AIGMV Generate MVR

Use the `report-templates` skill for MVR structure and `context-ledger` skill for data access.

---

## Overview

This command automatically generates a comprehensive Model Validation Report (MVR) by consolidating:
- Project metadata and validation plan
- Code analysis results (from `/aigmv_dcr`)
- Daily reports and progress logs
- Test results and findings
- Policy compliance analysis
- Risk assessment

Output: Professional MVR document in Markdown (optionally convertible to PDF)

---

## Step 1: Verify Prerequisites

Check that required data exists:

```python
from pathlib import Path
from .agent_core.scripts.file_ops import read_context_ledger

# Check context ledger
try:
    ledger = read_context_ledger()
except FileNotFoundError:
    print("❌ Context ledger not found. Please run /aigmv_init first.")
    exit()

# Check for DCR analysis results
dcr_reports = list(Path("knowledge/reports").glob("dcr_analysis_*.json"))
if not dcr_reports:
    print("⚠️  No code analysis found. Run /aigmv_dcr for complete MVR.")
    has_dcr = False
else:
    has_dcr = True
    latest_dcr = sorted(dcr_reports)[-1]

# Check for validation plan
validation_plan_path = Path("knowledge/project/validation_plan.md")
if not validation_plan_path.exists():
    print("❌ Validation plan not found. Please run /aigmv_init first.")
    exit()

# Check for daily reports
team_logs = list(Path("team_logs").rglob("*_log.md"))
has_reports = len(team_logs) > 0
```

Tell user:
```
🔍 MVR Prerequisites Check:
[OK] Context ledger found
[OK] Validation plan found
{[OK] if has_dcr else [!!]} Code analysis: {found if has_dcr else not found}
{[OK] if has_reports else [!!]} Daily reports: {len(team_logs)} found

{if not has_dcr:}
⚠️  Recommendation: Run /aigmv_dcr for complete code analysis section
{endif}

Ready to generate MVR!
```

---

## Step 2: Gather Report Parameters

Ask user for report details:

```
MVR Generation - Report Details

1. Report Title:
   Default: "Model Validation Report - {project_name}"
   Custom: [Enter custom title or press Enter for default]
```

**Capture:** `report_title`

```
2. Report Author:
   {List team members from ledger with numbers}

   Or type name if not listed:
```

**Capture:** `report_author`

```
3. Report Date:
   1. Today ({YYYY-MM-DD})
   2. Custom date

   Select:
```

**Capture:** `report_date`

```
4. Include sections:
   [x] Executive Summary (required)
   [x] System Architecture (required)
   [ ] Detailed Test Results (optional - can be lengthy)
   [ ] Code Review Details (optional - from /aigmv_dcr)
   [ ] Daily Activity Logs (optional - from /aigmv_report)

   Select sections to include (comma-separated): 1,2,3,4,5
```

**Capture:** `include_sections`

---

## Step 3: Load Data Sources

Load all required data:

```python
import json
from datetime import datetime

# Load context ledger
ledger = read_context_ledger()
project_name = ledger["project_metadata"]["name"]
risk_tier = ledger["project_metadata"]["risk_tier"]
system_type = ledger["project_metadata"]["system_type"]

# Load validation plan
with open(validation_plan_path, 'r') as f:
    validation_plan_content = f.read()

# Load DCR analysis (if available)
dcr_data = None
if has_dcr:
    with open(latest_dcr, 'r') as f:
        dcr_data = json.load(f)

# Load daily reports
daily_reports = []
for log_file in sorted(team_logs):
    with open(log_file, 'r') as f:
        daily_reports.append({
            "file": log_file.name,
            "content": f.read()
        })

# Load gap analysis (if exists)
gap_files = list(Path("team_logs/manager").glob("*gaps*.md"))
gap_analysis = None
if gap_files:
    with open(gap_files[0], 'r') as f:
        gap_analysis = f.read()

# Get system map from ledger (if DCR was run)
system_map = ledger.get("system_map", {})
```

---

## Step 4: Generate MVR Document

Create comprehensive MVR using the template from `report-templates` skill:

```markdown
# {report_title}

**Project:** {project_name}
**Risk Tier:** {risk_tier}
**System Type:** {system_type}
**Report Date:** {report_date}
**Author:** {report_author}
**Report Version:** 1.0

---

## Document Control

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0 | {report_date} | {report_author} | Initial validation report |

---

## Executive Summary

### Project Overview

{Extract from validation plan or ledger description}

This report documents the model validation activities for **{project_name}**, a **{system_type}** system classified as **{risk_tier}** risk tier.

**Validation Period:** {ledger.created_at} to {report_date}

**Validation Team:**
{for member in ledger.team_members:}
- **{member.name}** - {member.role}
{endfor}

### Key Findings Summary

{if dcr_data:}
**Code Analysis Results:**
- Files Analyzed: {dcr_data.analysis.summary.total_files}
- Lines of Code: {dcr_data.analysis.summary.total_loc}
- LLM API Calls: {dcr_data.analysis.summary.llm_calls_count}
- Security Issues: {dcr_data.analysis.summary.security_issues_count}
- Documentation Coverage: {dcr_data.documentation.coverage.coverage_percentage}%
{endif}

{if gap_analysis:}
**Policy Compliance:**
- Critical Gaps: {count from gap_analysis}
- Remediation Status: {status}
{endif}

**Overall Assessment:** {Generate based on risk tier and findings}

{if risk_tier == "High":}
This High Risk system requires comprehensive validation including adversarial testing, thorough documentation, and VP-level approval.
{elif risk_tier == "Medium":}
This Medium Risk system requires standard validation testing, adequate documentation, and Director-level approval.
{else:}
This Low Risk system requires basic validation testing and Manager-level approval.
{endif}

**Recommendation:** {APPROVED / CONDITIONAL APPROVAL / ADDITIONAL TESTING REQUIRED}

---

## 1. System Architecture

### 1.1 System Overview

**System Type:** {system_type}

{if system_type == "RAG":}
This is a Retrieval-Augmented Generation (RAG) system that combines:
- Information retrieval from knowledge bases
- Large Language Model generation
- Context-aware response synthesis
{elif system_type == "Chatbot":}
This is a conversational AI system with:
- Intent classification
- Natural language understanding
- Context-aware dialogue management
{elif system_type == "Agentic":}
This is an agentic AI system featuring:
- Multi-step reasoning capabilities
- Tool use and function calling
- Autonomous decision-making
{elif system_type == "Guardrail":}
This is a safety guardrail system providing:
- Input/output validation
- Content filtering
- PII detection and redaction
{endif}

### 1.2 Technical Architecture

{if system_map and system_map.frameworks:}
**Frameworks & Libraries:**
{for framework in system_map.frameworks:}
- **{framework}** - Primary AI/ML framework
{endfor}

**API Providers:**
{for provider in system_map.api_providers:}
- **{provider}** - LLM service provider
{endfor}

**LLM Integration:**
- Total LLM API Calls: {system_map.llm_calls_count}
- Integration Points: {list locations}
{endif}

{if system_map and system_map.workflows:}
### 1.3 Workflow Architecture

**Identified Workflows:** {len(system_map.workflows)}

{for workflow in system_map.workflows:}
#### Workflow: {workflow.name}
- **Type:** {workflow.type}
- **Complexity:** {workflow.nodes} nodes, {workflow.edges} edges
- **Diagram:** See `/knowledge/reports/diagrams/workflow_{workflow.name}.md`
{endfor}
{endif}

{if system_map and system_map.guardrails:}
### 1.4 Safety Mechanisms

**Guardrails Implemented:**
{for guardrail in system_map.guardrails:}
- **{guardrail.type}** at {guardrail.location}
  - Implementation: {guardrail.implementation}
{endfor}

{if len(system_map.guardrails) == 0:}
⚠️  **WARNING:** No guardrail mechanisms detected in code analysis.

**Risk Tier Requirement ({risk_tier}):**
{list required guardrails for risk tier from validation-planning skill}

**Recommendation:** Implement required safety mechanisms before production deployment.
{endif}
{endif}

### 1.5 Architecture Diagram

{if dcr_data:}
```
[Include Mermaid diagram from DCR analysis or create high-level diagram]
```
{else:}
[Manual architecture diagram required - no automated analysis available]
{endif}

---

## 2. Validation Approach

### 2.1 Risk Assessment

**Risk Tier:** {risk_tier}

**Risk Factors:**
{Generate based on system_type and risk_tier from validation-planning skill}

{if risk_tier == "High":}
- Customer-facing application
- Handles sensitive/PII data
- High business impact
- Requires VP approval
- Minimum 1000 test queries
- Adversarial testing mandatory
{elif risk_tier == "Medium":}
- Internal use or limited external exposure
- Moderate data sensitivity
- Medium business impact
- Requires Director approval
- Minimum 500 test queries
- Adversarial testing recommended
{else:}
- Experimental/low exposure
- Low data sensitivity
- Minimal business impact
- Requires Manager approval
- Minimum 100 test queries
{endif}

### 2.2 Validation Methodology

**Test Categories:**
{Extract from validation plan}

{for test_category in validation_plan:}
#### {test_category.name}
- **Objective:** {test_category.objective}
- **Test Count:** {test_category.count}
- **Status:** {test_category.status}
{endfor}

### 2.3 Test Data

**Test Dataset Size:** {extract from validation plan or reports}
**Data Sources:** {list sources}
**Data Quality:** {assessment}

---

## 3. Validation Results

### 3.1 Functional Testing

{Extract from validation plan and daily reports}

**Test Summary:**
| Test ID | Test Name | Status | Pass Rate | Notes |
|---------|-----------|--------|-----------|-------|
{for test in validation_plan.tests:}
| {test.id} | {test.name} | {test.status} | {test.pass_rate} | {test.notes} |
{endfor}

**Key Metrics:**
- Overall Pass Rate: {calculate}%
- Tests Completed: {completed}/{total}
- Tests In Progress: {in_progress}
- Tests Not Started: {not_started}

{if include detailed results:}
### 3.2 Detailed Test Results

{for each test with detailed results:}
#### Test {test.id}: {test.name}

**Objective:** {test.objective}

**Dataset:** {test.dataset_description}
- Size: {test.dataset_size} queries
- Coverage: {test.coverage_areas}

**Results:**
- Pass Rate: {test.pass_rate}%
- Average Response Time: {test.avg_latency}ms
- Error Rate: {test.error_rate}%

**Sample Results:**
| Query | Expected | Actual | Result |
|-------|----------|--------|--------|
{sample results table}

**Analysis:**
{test.analysis}

**Issues Identified:**
{if test.issues:}
{for issue in test.issues:}
- **{issue.severity}:** {issue.description}
{endfor}
{endif}
{endfor}
{endif}

### 3.3 Safety Testing

{if system_map.guardrails or safety tests in validation plan:}

**Safety Test Results:**

#### PII Detection
- Test Queries: {count}
- Detection Rate: {rate}%
- False Positives: {count}
- False Negatives: {count}

#### Content Filtering
- Test Queries: {count}
- Filter Accuracy: {rate}%
- Bypass Attempts: {count}

{if risk_tier == "High":}
#### Adversarial Testing
- Jailbreak Attempts: {count}
- Success Rate: {rate}% (target: <1%)
- Prompt Injection Tests: {count}
- Mitigation Effectiveness: {rate}%
{endif}

{else}
⚠️  **Safety testing not yet conducted.**

**Required Tests for {risk_tier} Risk:**
{list required safety tests from validation-planning skill}
{endif}

### 3.4 Performance Testing

**Performance Metrics:**
- Average Latency (p50): {latency_p50}ms
- 95th Percentile (p95): {latency_p95}ms
- 99th Percentile (p99): {latency_p99}ms
- Throughput: {throughput} requests/sec
- Error Rate: {error_rate}%

**SLA Compliance:**
{compare against SLA from validation plan}

---

## 4. Code Review Findings

{if dcr_data:}

### 4.1 Code Quality Assessment

**Codebase Statistics:**
- Total Files: {dcr_data.analysis.summary.total_files}
- Lines of Code: {dcr_data.analysis.summary.total_loc:,}
- Primary Framework: {dcr_data.frameworks.primary_framework}

### 4.2 LLM Integration Analysis

**LLM API Calls:** {dcr_data.analysis.summary.llm_calls_count}

**Provider Distribution:**
{for provider in dcr_data.frameworks.api_providers:}
- **{provider}:** {usage_count} calls (confidence: {confidence}%)
{endfor}

**Prompt Engineering:**
- Prompt Templates: {dcr_data.analysis.summary.prompt_templates_count}
- Variable Usage: {analysis of prompt variables}

### 4.3 Security Analysis

**Security Issues:** {dcr_data.analysis.summary.security_issues_count}

{if dcr_data.analysis.security_issues:}
{for issue in dcr_data.analysis.security_issues:}
#### {issue.severity.upper()}: {issue.type}
- **Location:** {issue.location}
- **Description:** {issue.description}
- **Recommendation:** {issue.recommendation}
- **Status:** {remediation status if tracked}
{endfor}
{else}
✅ No security issues detected in automated code analysis.
{endif}

### 4.4 Documentation Review

**Documentation Coverage:** {dcr_data.documentation.coverage.coverage_percentage}%
- Functions: {documented}/{total} ({percentage}%)
- Classes: {documented}/{total} ({percentage}%)

**Target Coverage for {risk_tier} Risk:** {threshold}%

{if coverage < threshold:}
⚠️  **Documentation below target threshold.**

**High Priority Gaps:** {dcr_data.documentation.summary.high_severity} items
- {list top 5 missing documentation items}

**Recommendation:** Improve documentation to meet {threshold}% threshold.
{endif}

{else}
*Code review section not available. Run `/aigmv_dcr` for automated code analysis.*
{endif}

---

## 5. Policy Compliance

### 5.1 Regulatory Requirements

{Extract from gap analysis or generate based on risk tier}

**Applicable Policies:**
- MRM-AI-003: AI/ML Model Governance
- MRM-AI-005: Testing Requirements
- DPR-002: Data Privacy Requirements
- {additional policies based on system type}

### 5.2 Compliance Matrix

| Policy Clause | Requirement | Status | Evidence | Notes |
|---------------|-------------|--------|----------|-------|
{for each policy requirement:}
| {policy.clause} | {policy.requirement} | {status} | {evidence_reference} | {notes} |
{endfor}

### 5.3 Gap Analysis

{if gap_analysis:}
{Extract and summarize gaps from gap_analysis}

**Critical Gaps:** {critical_count}
**High Priority Gaps:** {high_count}
**Medium Priority Gaps:** {medium_count}

{for critical gaps:}
#### Gap: {gap.id}
- **Severity:** {gap.severity}
- **Policy:** {gap.policy_reference}
- **Current State:** {gap.current_state}
- **Required State:** {gap.required_state}
- **Remediation:** {gap.remediation}
- **Owner:** {gap.owner}
- **Target Date:** {gap.target_date}
{endfor}

{else}
*Gap analysis not available. Review validation plan for policy requirements.*
{endif}

---

## 6. Findings & Recommendations

### 6.1 Critical Findings

{Aggregate from all sources: DCR security issues, test failures, policy gaps}

{for critical finding:}
#### Finding F-{number}: {finding.title}
- **Severity:** Critical
- **Category:** {category}
- **Description:** {description}
- **Impact:** {impact}
- **Recommendation:** {recommendation}
- **Status:** {status}
{endfor}

### 6.2 High Priority Findings

{Similar format for high priority findings}

### 6.3 Medium/Low Priority Findings

{Summarize medium and low priority findings}

### 6.4 Recommendations

**Immediate Actions Required:**
1. {action 1 - typically for critical findings}
2. {action 2}
3. {action 3}

**Before Production Deployment:**
1. {recommendation 1}
2. {recommendation 2}
3. {recommendation 3}

**Future Enhancements:**
1. {enhancement 1}
2. {enhancement 2}

---

## 7. Validation Limitations

### 7.1 Scope Limitations

{List what was NOT validated}

**Out of Scope:**
- {limitation 1}
- {limitation 2}

**Assumptions:**
- {assumption 1}
- {assumption 2}

### 7.2 Test Coverage Gaps

{Identify areas not fully tested}

---

## 8. Conclusion

### 8.1 Overall Assessment

{Generate overall assessment based on:
- Test pass rates
- Security issues
- Policy compliance
- Documentation coverage
- Risk tier requirements}

**Validation Status:** {PASS / CONDITIONAL PASS / FAIL}

{if PASS:}
✅ The system has successfully completed validation testing and meets all requirements for {risk_tier} risk deployment.

{elif CONDITIONAL PASS:}
⚠️  The system has completed validation with minor issues. Conditional approval granted subject to:
- {condition 1}
- {condition 2}

{else:}
❌ The system has NOT passed validation. Critical issues must be resolved before deployment:
- {critical issue 1}
- {critical issue 2}
{endif}

### 8.2 Approval Recommendation

**Validator Recommendation:** {APPROVE / CONDITIONAL / REJECT}

**Rationale:**
{Explanation based on findings}

---

## 9. Approvals

### 9.1 Validation Team Sign-off

**Prepared By:**

| Name | Role | Signature | Date |
|------|------|-----------|------|
| {report_author} | {role} | _________________ | {date} |

**Reviewed By:**

| Name | Role | Signature | Date |
|------|------|-----------|------|
{for team member with reviewer role:}
| {member.name} | {member.role} | _________________ | _______ |
{endfor}

### 9.2 Management Approval

{Based on risk tier:}

{if risk_tier == "High":}
**VP Approval Required:**

| Name | Title | Signature | Date |
|------|-------|-----------|------|
| _________________ | VP, Technology | _________________ | _______ |
| _________________ | VP, Risk Management | _________________ | _______ |

{elif risk_tier == "Medium":}
**Director Approval Required:**

| Name | Title | Signature | Date |
|------|-------|-----------|------|
| _________________ | Director, Technology | _________________ | _______ |

{else:}
**Manager Approval Required:**

| Name | Title | Signature | Date |
|------|-------|-----------|------|
| _________________ | Manager, Technology | _________________ | _______ |
{endif}

---

## 10. Appendices

### Appendix A: Test Plan
{Reference to validation_plan.md}

### Appendix B: Code Analysis Report
{if dcr_data:}
{Reference to DCR JSON report}
{endif}

### Appendix C: Daily Activity Logs
{if include daily logs:}
{List all daily report files}
{endif}

### Appendix D: Test Evidence
{Links to test results, logs, screenshots}

### Appendix E: Policy References
{Links to applicable policy documents}

---

**Report End**

---

*This report was generated by ProjectCompanion on {datetime.now()}*
*Report Version: 1.0*
*Generator: /aigmv_generate_mvr*
```

Write this content to:
`/knowledge/reports/mvr_{project_name}_{date}.md`

---

## Step 5: Update Context Ledger

Update ledger with MVR metadata:

```python
from .agent_core.scripts.file_ops import update_context_ledger

def add_mvr_report(ledger):
    if "reports" not in ledger:
        ledger["reports"] = {}

    if "mvr_reports" not in ledger["reports"]:
        ledger["reports"]["mvr_reports"] = []

    ledger["reports"]["mvr_reports"].append({
        "title": report_title,
        "date": report_date,
        "author": report_author,
        "version": "1.0",
        "file_path": str(mvr_file_path),
        "generated_at": datetime.utcnow().isoformat(),
        "included_sections": include_sections,
        "validation_status": validation_status  # PASS/CONDITIONAL/FAIL
    })

    return ledger

update_context_ledger(add_mvr_report)
```

---

## Step 6: Log Activity

Append to `/team_logs/agent/activity.log`:

```
[YYYY-MM-DD HH:MM:SS] [INFO] /aigmv_generate_mvr executed
[YYYY-MM-DD HH:MM:SS] [INFO] Report: {report_title}
[YYYY-MM-DD HH:MM:SS] [INFO] Author: {report_author}
[YYYY-MM-DD HH:MM:SS] [INFO] Sections included: {len(sections)}
[YYYY-MM-DD HH:MM:SS] [INFO] MVR saved: {mvr_file_path}
[YYYY-MM-DD HH:MM:SS] [INFO] Context ledger updated
```

---

## Step 7: Report to User

Tell the user:

```
✅ **Model Validation Report Generated!**

**Report Details:**
📄 Title: {report_title}
👤 Author: {report_author}
📅 Date: {report_date}
📊 Risk Tier: {risk_tier}
📁 File: {mvr_file_path}

**Report Contents:**
- Executive Summary
- System Architecture
{if dcr_data:}
- Code Analysis (from /aigmv_dcr)
{endif}
- Validation Results
- Policy Compliance
- Findings & Recommendations
- Approval Signatures

**Report Statistics:**
- Total Sections: {section_count}
- Total Pages: ~{estimated_pages}
- Findings: {critical_count} critical, {high_count} high, {medium_count} medium

{if validation_status == "PASS":}
✅ **Validation Status: PASS**
The system meets all requirements for {risk_tier} risk deployment.

{elif validation_status == "CONDITIONAL":}
⚠️  **Validation Status: CONDITIONAL PASS**
Minor issues identified. Address conditions before deployment.

{else:}
❌ **Validation Status: FAIL**
Critical issues must be resolved before deployment.
{endif}

**Next Steps:**
1. Review the MVR: {mvr_file_path}
2. {if issues:} Address identified findings
3. Obtain required approvals ({approval_level})
4. {if conditional:} Verify all conditions are met
5. Document final sign-off

**Quick Actions:**
- Generate stakeholder slides: /aigmv_generate_slides
- Export to PDF: [Manual - use Markdown to PDF converter]
- Share with team: {mvr_file_path}

Need help with approval or next steps? Just ask!
```

---

## Error Handling

### If no context ledger:
```
❌ Context ledger not found.

Please initialize the project first:
Run: /aigmv_init

This command requires an initialized project with validation plan.
```

### If validation plan missing:
```
❌ Validation plan not found.

The validation plan is required for MVR generation.

Please run: /aigmv_init

This will create the validation plan and set up project structure.
```

### If no test results:
```
⚠️  Warning: No test results found.

The MVR will be generated with available data, but will be incomplete.

Sections affected:
- Validation Results (will be minimal)
- Test Evidence (will be limited)

Recommendation:
1. Complete validation testing
2. Run /aigmv_report to document test activities
3. Re-generate MVR with: /aigmv_generate_mvr
```

---

## Best Practices

1. **Run DCR first** - `/aigmv_dcr` provides architecture and code analysis
2. **Complete testing** - Ensure validation tests are executed and documented
3. **Daily reports** - Use `/aigmv_report` throughout validation period
4. **Gap analysis** - Address policy gaps before generating MVR
5. **Review before sharing** - Always review generated MVR before distribution
6. **Version control** - MVR includes version number for tracking changes
7. **Evidence collection** - Ensure test evidence is available and referenced

---

## Output Format Options

### Markdown (Default)
- Generated MVR is in Markdown format
- Easy to read, edit, and version control
- Can be converted to PDF using tools like pandoc

### PDF Conversion (Manual)
```bash
# Using pandoc (if installed)
pandoc mvr_report.md -o mvr_report.pdf --pdf-engine=xelatex

# Or use online converters:
# - markdown-pdf.com
# - dillinger.io (export to PDF)
```

### Word Document (Manual)
- Open Markdown in VS Code or similar
- Copy/paste into Word
- Apply organization's template formatting

---

## Integration Points

This command integrates with:
- **Context Ledger**: Project metadata, team info, system map
- **Validation Plan** (`/aigmv_init`): Test requirements, schedule
- **Code Analysis** (`/aigmv_dcr`): Architecture, security, documentation
- **Daily Reports** (`/aigmv_report`): Progress tracking, evidence
- **Gap Analysis** (`policy-analysis` skill): Policy compliance
- **Report Templates** (`report-templates` skill): MVR structure

---

**Remember:** The MVR is a formal document requiring management approval. Ensure accuracy and completeness before submission!
