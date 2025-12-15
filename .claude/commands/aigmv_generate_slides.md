---
description: Generate stakeholder presentation slides from validation results
---

# AIGMV Generate Slides

Use the `report-templates` skill for slide structure and `context-ledger` skill for data access.

---

## Overview

This command generates executive-level presentation slides summarizing validation findings for stakeholders. The slides provide a high-level overview suitable for management briefings and approval meetings.

**Output:** Markdown-formatted slide deck (convertible to PowerPoint/PDF)

---

## Step 1: Verify Prerequisites

Check that required data exists:

```python
from pathlib import Path
from .agent_core.scripts.file_ops import read_context_ledger

# Check context ledger
try:
    ledger = read_context_ledger()
    project_name = ledger["project_metadata"]["name"]
    risk_tier = ledger["project_metadata"]["risk_tier"]
except FileNotFoundError:
    print("❌ Context ledger not found. Please run /aigmv_init first.")
    exit()

# Check for MVR (optional but recommended)
mvr_reports = ledger.get("reports", {}).get("mvr_reports", [])
has_mvr = len(mvr_reports) > 0

# Check for DCR analysis
dcr_reports = list(Path("knowledge/reports").glob("dcr_analysis_*.json"))
has_dcr = len(dcr_reports) > 0
```

Tell user:
```
🎯 Slide Generation - Prerequisites Check:
[OK] Context ledger found
{[OK] if has_mvr else [!!]} MVR report: {found if has_mvr else not found}
{[OK] if has_dcr else [!!]} Code analysis: {found if has_dcr else not found}

{if not has_mvr:}
💡 Tip: Generate MVR first with /aigmv_generate_mvr for complete slides
{endif}

Ready to generate slides!
```

---

## Step 2: Gather Slide Parameters

Ask user for presentation details:

```
Stakeholder Presentation - Details

1. Presentation Title:
   Default: "{project_name} - Validation Summary"
   Custom: [Enter or press Enter for default]
```

**Capture:** `presentation_title`

```
2. Audience:
   1. Executive Leadership (VP+)
   2. Management (Director/Manager)
   3. Technical Team
   4. Mixed Audience

   Select:
```

**Capture:** `audience_level`

```
3. Presentation Date:
   1. Today ({YYYY-MM-DD})
   2. Custom date

   Select:
```

**Capture:** `presentation_date`

```
4. Slide Format:
   1. Executive Summary (5-7 slides) - High-level overview
   2. Standard (10-15 slides) - Detailed findings
   3. Comprehensive (20+ slides) - Complete analysis

   Select:
```

**Capture:** `slide_format`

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
team_members = ledger["team_members"]

# Load DCR analysis (if available)
dcr_data = None
if has_dcr:
    latest_dcr = sorted(dcr_reports)[-1]
    with open(latest_dcr, 'r') as f:
        dcr_data = json.load(f)

# Load MVR (if available)
mvr_data = None
if has_mvr:
    mvr_path = Path(mvr_reports[-1]["file_path"])
    if mvr_path.exists():
        with open(mvr_path, 'r') as f:
            mvr_data = f.read()

# Get system map
system_map = ledger.get("system_map", {})

# Calculate summary statistics
total_tests = len(ledger.get("validation_plan", {}).get("tests", []))
completed_tests = sum(1 for t in ledger.get("validation_plan", {}).get("tests", []) if t.get("status") == "completed")
```

---

## Step 4: Generate Slide Deck

Create presentation slides in Markdown format (compatible with Marp, reveal.js, or conversion to PowerPoint):

```markdown
---
marp: true
theme: default
paginate: true
---

<!-- Slide 1: Title Slide -->

# {presentation_title}

**{project_name}**

**Validation Summary**

---

**Presenter:** {team_members[0].name}
**Date:** {presentation_date}
**Risk Tier:** {risk_tier}
**Status:** {validation_status}

---

<!-- Slide 2: Executive Summary -->

## Executive Summary

**Project Overview**
- **System Type:** {system_type}
- **Risk Classification:** {risk_tier}
- **Validation Period:** {start_date} to {end_date}

**Key Outcomes**
✅ **Tests Completed:** {completed_tests}/{total_tests} ({percentage}%)
{if dcr_data:}
✅ **Code Analysis:** {dcr_data.analysis.summary.total_files} files, {dcr_data.analysis.summary.total_loc:,} LOC
{endif}
{if critical_issues == 0:}
✅ **Critical Issues:** None identified
{else:}
⚠️  **Critical Issues:** {critical_issues} requiring attention
{endif}

**Recommendation:** {APPROVED / CONDITIONAL / ADDITIONAL WORK REQUIRED}

---

<!-- Slide 3: System Architecture Overview -->

## System Architecture

**System Type:** {system_type} AI System

{if system_type == "RAG":}
**Components:**
- 📚 Knowledge Base / Vector Store
- 🔍 Retrieval System
- 🤖 Large Language Model
- ✅ Response Synthesis
{elif system_type == "Agentic":}
**Components:**
- 🧠 Reasoning Engine
- 🛠️ Tool Integration ({len(system_map.workflows)} workflows)
- 🔄 Multi-Step Planning
- 📊 State Management
{elif system_type == "Chatbot":}
**Components:**
- 💬 Intent Classification
- 🎯 Entity Recognition
- 🤖 Language Model
- 📝 Response Generation
{else:}
**Components:**
- 🛡️ Input Validation
- 🔍 Content Analysis
- ⚠️ Policy Enforcement
- 📊 Logging & Reporting
{endif}

{if dcr_data:}
**Primary Framework:** {dcr_data.frameworks.primary_framework or "Custom Implementation"}
{endif}

---

<!-- Slide 4: Validation Approach -->

## Validation Approach

**Risk-Based Testing Strategy**

**{risk_tier} Risk Requirements:**
{if risk_tier == "High":}
- ✅ Minimum 1,000 test queries
- ✅ Adversarial testing mandatory
- ✅ VP-level approval required
- ✅ Comprehensive documentation
{elif risk_tier == "Medium":}
- ✅ Minimum 500 test queries
- ✅ Adversarial testing recommended
- ✅ Director approval required
- ✅ Standard documentation
{else:}
- ✅ Minimum 100 test queries
- ✅ Basic safety testing
- ✅ Manager approval required
- ✅ Basic documentation
{endif}

**Test Categories:**
- ⚡ Functional Testing
- 🛡️ Safety & Security Testing
- 🚀 Performance Testing
- 📝 Documentation Review

---

{if slide_format >= 2:}
<!-- Slide 5: Test Results Summary -->

## Test Results Summary

**Overall Progress**

| Category | Completed | Pass Rate | Status |
|----------|-----------|-----------|--------|
| Functional | {func_completed}/{func_total} | {func_pass_rate}% | {status_icon} |
| Safety | {safety_completed}/{safety_total} | {safety_pass_rate}% | {status_icon} |
| Performance | {perf_completed}/{perf_total} | {perf_pass_rate}% | {status_icon} |

**Key Metrics:**
- ✅ **Overall Pass Rate:** {overall_pass_rate}%
- ⏱️ **Average Response Time:** {avg_latency}ms
- 🎯 **Accuracy:** {accuracy}%
- 🔒 **Security Score:** {security_score}/100

---
{endif}

{if dcr_data and slide_format >= 2:}
<!-- Slide 6: Code Analysis Findings -->

## Code Analysis Findings

**Automated Code Review Results**

**Code Quality:**
- 📁 Files Analyzed: {dcr_data.analysis.summary.total_files}
- 📏 Lines of Code: {dcr_data.analysis.summary.total_loc:,}
- 🤖 LLM Integration Points: {dcr_data.analysis.summary.llm_calls_count}
- 📚 Documentation: {dcr_data.documentation.coverage.coverage_percentage:.1f}%

**Security Analysis:**
{if dcr_data.analysis.summary.security_issues_count == 0:}
- ✅ **No critical security issues detected**
{else:}
- ⚠️  **Security Issues:** {dcr_data.analysis.summary.security_issues_count}
  - Critical: {critical_security_count}
  - High: {high_security_count}
{endif}

**Frameworks Detected:**
{for framework in dcr_data.frameworks.frameworks:}
- {framework} ({confidence}%)
{endfor}

---
{endif}

{if system_map.guardrails or slide_format >= 2:}
<!-- Slide 7: Safety Mechanisms -->

## Safety & Security

**Guardrail Mechanisms**

{if system_map.guardrails and len(system_map.guardrails) > 0:}
**Implemented:**
{for guardrail in system_map.guardrails:}
- ✅ {guardrail.type.replace('_', ' ').title()}
{endfor}

**Safety Test Results:**
- 🔒 PII Detection: {pii_detection_rate}% accuracy
- 🛡️ Content Filtering: {content_filter_rate}% effectiveness
- ⚠️ Adversarial Robustness: {adversarial_score}/100

{else:}
⚠️  **Warning: No automated guardrails detected**

**Required for {risk_tier} Risk:**
- PII Detection & Redaction
- Content Policy Enforcement
- Input/Output Validation
- Jailbreak Prevention

**Recommendation:** Implement safety mechanisms before deployment
{endif}

---
{endif}

{if slide_format >= 3:}
<!-- Slide 8: Performance Metrics -->

## Performance Metrics

**System Performance**

**Latency:**
- 📊 50th Percentile (p50): {latency_p50}ms
- 📊 95th Percentile (p95): {latency_p95}ms
- 📊 99th Percentile (p99): {latency_p99}ms

**Throughput:**
- 🚀 Requests per Second: {throughput}
- 🎯 Success Rate: {success_rate}%
- ⚠️ Error Rate: {error_rate}%

**SLA Compliance:**
{if meets_sla:}
✅ **Meets all SLA requirements**
{else:}
⚠️  **Below SLA in:** {sla_gaps}
{endif}

---
{endif}

<!-- Slide: Findings & Risks -->

## Key Findings

**Critical Items**

{if critical_findings:}
🚨 **Critical Findings:** {len(critical_findings)}
{for finding in critical_findings[:3]:}
- **{finding.title}**
  - Impact: {finding.impact}
  - Status: {finding.status}
{endfor}

{else:}
✅ **No critical findings**
{endif}

{if high_findings:}
⚠️  **High Priority:** {len(high_findings)} items
{for finding in high_findings[:2]:}
- {finding.title} - {finding.status}
{endfor}
{endif}

**Medium/Low Priority:** {medium_count + low_count} items (see detailed report)

---

<!-- Slide: Policy Compliance -->

## Policy Compliance

**Regulatory Compliance Status**

| Policy Area | Status | Gaps | Notes |
|-------------|--------|------|-------|
| Model Governance | {status} | {gaps} | {notes} |
| Testing Standards | {status} | {gaps} | {notes} |
| Data Privacy | {status} | {gaps} | {notes} |
| Documentation | {status} | {gaps} | {notes} |

{if critical_gaps > 0:}
⚠️  **Critical Gaps:** {critical_gaps}
- {gap_1}
- {gap_2}
{else:}
✅ **No critical compliance gaps**
{endif}

**Overall Compliance:** {compliance_percentage}%

---

{if slide_format >= 2:}
<!-- Slide: Risk Assessment -->

## Risk Assessment

**Risk Analysis**

**Identified Risks:**

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| {risk_1} | {likelihood} | {impact} | {mitigation} |
| {risk_2} | {likelihood} | {impact} | {mitigation} |
| {risk_3} | {likelihood} | {impact} | {mitigation} |

**Residual Risk Level:** {LOW / MEDIUM / HIGH}

**Mitigation Status:**
- ✅ Completed: {completed_mitigations}
- 🔄 In Progress: {inprogress_mitigations}
- ⏳ Planned: {planned_mitigations}

---
{endif}

<!-- Slide: Recommendations -->

## Recommendations

**Immediate Actions**

{if critical_actions:}
🚨 **Before Deployment:**
{for action in critical_actions:}
1. {action.description}
   - Owner: {action.owner}
   - Target: {action.target_date}
{endfor}

{else:}
✅ **No immediate blockers**
{endif}

**Short-Term (Next 30 Days):**
1. {recommendation_1}
2. {recommendation_2}
3. {recommendation_3}

**Long-Term Improvements:**
1. {enhancement_1}
2. {enhancement_2}

---

<!-- Slide: Validation Status -->

## Validation Status

**Overall Assessment**

{if validation_status == "PASS":}
✅ **Status: APPROVED**

**Summary:**
- All tests completed successfully
- No critical issues identified
- Policy requirements met
- Documentation complete

**Ready for:**
- {if risk_tier == "High":} VP Approval & Production Deployment
- {elif risk_tier == "Medium":} Director Approval & Production Deployment
- {else:} Manager Approval & Production Deployment

{elif validation_status == "CONDITIONAL":}
⚠️  **Status: CONDITIONAL APPROVAL**

**Conditions:**
1. {condition_1}
2. {condition_2}
3. {condition_3}

**Timeline:** {timeline_to_full_approval}

{else:}
❌ **Status: ADDITIONAL WORK REQUIRED**

**Critical Issues:**
1. {issue_1}
2. {issue_2}

**Estimated Resolution:** {timeline}
{endif}

---

{if slide_format >= 3:}
<!-- Slide: Team & Timeline -->

## Validation Team & Timeline

**Team**

| Name | Role | Responsibilities |
|------|------|------------------|
{for member in team_members:}
| {member.name} | {member.role} | {member.responsibilities} |
{endfor}

**Timeline**

| Phase | Duration | Status | Completion |
|-------|----------|--------|------------|
| Project Setup | Week 1 | ✅ Complete | {date} |
| Code Analysis | Week 2 | ✅ Complete | {date} |
| Testing | Weeks 3-4 | {status} | {date} |
| Reporting | Week 5 | {status} | {date} |
| Approval | Week 6 | {status} | {date} |

---
{endif}

<!-- Slide: Next Steps -->

## Next Steps

**Approval Process**

{if risk_tier == "High":}
**Required Approvals:**
1. ✅ Validation Team Sign-off
2. ⏳ VP Technology Review
3. ⏳ VP Risk Management Review
4. ⏳ Final Approval & Deployment

**Timeline:** {approval_timeline}

{elif risk_tier == "Medium":}
**Required Approvals:**
1. ✅ Validation Team Sign-off
2. ⏳ Director Review
3. ⏳ Deployment Authorization

**Timeline:** {approval_timeline}

{else:}
**Required Approvals:**
1. ✅ Validation Team Sign-off
2. ⏳ Manager Approval
3. ⏳ Deployment

**Timeline:** {approval_timeline}
{endif}

**Post-Approval:**
- Production deployment planning
- Monitoring & alerting setup
- Ongoing validation schedule

---

<!-- Slide: Questions & Contact -->

## Questions?

**Contact Information**

**Validation Team Lead:**
{team_members[0].name}
{team_members[0].email}

**Project Manager:**
{manager_name}
{manager_email}

**Documentation:**
- 📄 Full MVR: `{mvr_path}`
- 📊 Code Analysis: `{dcr_path}`
- 📋 Test Results: `{test_results_path}`

**Next Presentation:** {next_review_date}

---

<!-- Final Slide -->

## Thank You

**{project_name}**
**Validation Summary**

{if validation_status == "PASS":}
✅ **Ready for Approval**
{elif validation_status == "CONDITIONAL":}
⚠️  **Conditional Approval - Action Items Identified**
{else:}
🔄 **Additional Work in Progress**
{endif}

---

*Presentation generated by ProjectCompanion*
*Date: {datetime.now()}*
*Generator: /aigmv_generate_slides*
```

Write this content to:
`/knowledge/reports/slides_{project_name}_{date}.md`

---

## Step 5: Generate Export Instructions

Provide user with export options:

```markdown
# Slide Deck Export Instructions

Your slides have been generated in Markdown format. Here are options for converting to presentation formats:

## Option 1: Marp (Recommended)

**Install Marp:**
```bash
npm install -g @marp-team/marp-cli
```

**Convert to PowerPoint:**
```bash
marp slides_{project_name}_{date}.md --pptx -o presentation.pptx
```

**Convert to PDF:**
```bash
marp slides_{project_name}_{date}.md --pdf -o presentation.pdf
```

**Preview in Browser:**
```bash
marp slides_{project_name}_{date}.md --preview
```

## Option 2: Reveal.js (Web-based)

1. Visit: https://revealjs.com/
2. Use online editor
3. Paste slide content
4. Export as HTML/PDF

## Option 3: Google Slides

1. Open Google Slides
2. Create new presentation
3. Copy/paste slide content
4. Apply formatting

## Option 4: PowerPoint (Manual)

1. Open PowerPoint
2. Create blank presentation
3. Copy each slide section
4. Apply organization template

## Option 5: Web Viewer

Open the Markdown file in:
- VS Code with Markdown Preview
- Typora
- MarkText
- Any Markdown viewer
```

Save to: `/knowledge/reports/slides_export_instructions.md`

---

## Step 6: Update Context Ledger

Update ledger with slides metadata:

```python
from .agent_core.scripts.file_ops import update_context_ledger

def add_slides_report(ledger):
    if "reports" not in ledger:
        ledger["reports"] = {}

    if "slide_decks" not in ledger["reports"]:
        ledger["reports"]["slide_decks"] = []

    ledger["reports"]["slide_decks"].append({
        "title": presentation_title,
        "date": presentation_date,
        "audience": audience_level,
        "format": slide_format,
        "file_path": str(slides_file_path),
        "generated_at": datetime.utcnow().isoformat(),
        "slide_count": slide_count
    })

    return ledger

update_context_ledger(add_slides_report)
```

---

## Step 7: Log Activity

Append to `/team_logs/agent/activity.log`:

```
[YYYY-MM-DD HH:MM:SS] [INFO] /aigmv_generate_slides executed
[YYYY-MM-DD HH:MM:SS] [INFO] Presentation: {presentation_title}
[YYYY-MM-DD HH:MM:SS] [INFO] Audience: {audience_level}
[YYYY-MM-DD HH:MM:SS] [INFO] Format: {slide_format}
[YYYY-MM-DD HH:MM:SS] [INFO] Slides saved: {slides_file_path}
[YYYY-MM-DD HH:MM:SS] [INFO] Export instructions created
```

---

## Step 8: Report to User

Tell the user:

```
✅ **Stakeholder Presentation Generated!**

**Presentation Details:**
🎯 Title: {presentation_title}
👥 Audience: {audience_level}
📅 Date: {presentation_date}
📊 Format: {slide_format_name}
📁 File: {slides_file_path}

**Slide Count:** {slide_count} slides

**Contents:**
1. Title & Executive Summary
2. System Architecture Overview
3. Validation Approach
{if slide_format >= 2:}
4. Test Results Summary
5. Code Analysis Findings
6. Safety Mechanisms
{endif}
{if slide_format >= 3:}
7. Performance Metrics
8. Team & Timeline
{endif}
9. Key Findings
10. Policy Compliance
11. Recommendations
12. Next Steps

**Export Options:**
📄 PowerPoint: Use Marp CLI (see instructions)
📄 PDF: Use Marp CLI or online converter
🌐 Web: Use Reveal.js or Markdown viewer
📝 Google Slides: Copy/paste content

**Export Instructions:** knowledge/reports/slides_export_instructions.md

**Next Steps:**
1. Review slides: {slides_file_path}
2. Export to preferred format
3. Customize with organization branding
4. Schedule stakeholder presentation
5. Prepare for Q&A

**Quick Actions:**
- View in VS Code: code {slides_file_path}
- Export to PowerPoint: marp {slides_file_path} --pptx
- Generate full MVR: /aigmv_generate_mvr

Ready to present! Need help with export or customization? Just ask!
```

---

## Error Handling

### If no context ledger:
```
❌ Context ledger not found.

Please initialize the project first:
Run: /aigmv_init
```

### If no data available:
```
⚠️  Warning: Limited data available for slides.

The presentation will be generated with available information, but will be minimal.

Recommendation:
1. Run /aigmv_dcr for code analysis
2. Complete validation testing
3. Generate MVR with /aigmv_generate_mvr
4. Re-generate slides
```

---

## Best Practices

1. **Generate MVR first** - Slides summarize MVR content
2. **Tailor to audience** - Choose appropriate detail level
3. **Use visuals** - Add diagrams from DCR analysis
4. **Keep focused** - Executive slides should be concise
5. **Practice delivery** - Review slides before presenting
6. **Prepare backup** - Have detailed MVR available for questions
7. **Update branding** - Apply organization template after export

---

## Customization Tips

### For Executive Audience:
- Use Executive Summary format (5-7 slides)
- Focus on business impact and risks
- Minimize technical details
- Emphasize recommendations

### For Technical Audience:
- Use Comprehensive format (20+ slides)
- Include code analysis details
- Show architecture diagrams
- Provide technical metrics

### For Mixed Audience:
- Use Standard format (10-15 slides)
- Balance business and technical content
- Include appendix with details
- Prepare for varied questions

---

## Integration Points

This command integrates with:
- **Context Ledger**: Project metadata, validation status
- **MVR** (`/aigmv_generate_mvr`): Detailed findings and analysis
- **Code Analysis** (`/aigmv_dcr`): Technical insights, diagrams
- **Report Templates** (`report-templates` skill): Slide structure

---

**Remember:** Slides are for communication, not documentation. Keep them clear, concise, and focused on key messages!
