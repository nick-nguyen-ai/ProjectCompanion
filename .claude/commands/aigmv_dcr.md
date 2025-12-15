---
description: Deep Code Review - Analyze GenAI codebase for validation
---

# AIGMV Deep Code Reviewer (DCR)

Use the `code-patterns` skill for GenAI framework detection patterns.

---

## Overview

This command performs comprehensive analysis of a GenAI codebase including:
1. AST-based code analysis (LLM calls, prompts, RAG components)
2. Framework detection (LangChain, LlamaIndex, etc.)
3. Workflow extraction (agentic patterns, state machines)
4. Documentation alignment checking
5. Security vulnerability scanning
6. System architecture mapping

---

## Step 1: Determine Code Location

Ask the user where the code is located:

```
Where is the code you'd like to analyze?

Options:
1. /dev_code/ (default location for project code)
2. Custom path (provide absolute or relative path)

Please select: 1 / 2
```

**Capture:** `code_path`

If custom path:
```
Please provide the full path to the codebase:
Example: D:\Projects\MyApp\src
```

**Validate:** Path exists and is readable

---

## Step 2: Verify Context Ledger

Read the context ledger to get project info:

```python
from .agent_core.scripts.file_ops import read_context_ledger

try:
    ledger = read_context_ledger()
    project_name = ledger["project_metadata"]["name"]
    risk_tier = ledger["project_metadata"]["risk_tier"]
except FileNotFoundError:
    # Prompt user to run /aigmv_init first
    print("❌ Context ledger not found. Please run /aigmv_init first.")
    exit()
```

---

## Step 3: Load Configuration

Read DCR plugin configuration:

```python
import yaml
from pathlib import Path

config_path = Path("tools/plugins/aigmv_dcr/config.yaml")
with open(config_path, 'r') as f:
    config = yaml.safe_load(f)

# Get risk-tier specific requirements
requirements = config["validation_requirements"].get(
    risk_tier.lower() + "_risk",
    config["validation_requirements"]["medium_risk"]
)
```

---

## Step 4: Run Code Analysis

Import and run the analyzer:

```python
import sys
sys.path.insert(0, "tools/plugins/aigmv_dcr")

from analyzer import CodeAnalyzer
from framework_detector import FrameworkDetector
from workflow_extractor import WorkflowExtractor
from doc_aligner import DocAligner
```

Tell the user:
```
🔍 Starting Deep Code Review...

This may take a few minutes depending on codebase size.

Analyzing:
- LLM API calls and patterns
- Framework usage
- Agentic workflows
- Documentation coverage
- Security vulnerabilities
```

### 4.1 AST Analysis

```python
from pathlib import Path

code_path = Path(code_path_str)

print("📊 Phase 1: AST Analysis")
analyzer = CodeAnalyzer()
analysis_result = analyzer.analyze_directory(code_path)

print(f"✅ Found {len(analysis_result.llm_calls)} LLM calls")
print(f"✅ Found {len(analysis_result.prompt_templates)} prompt templates")
print(f"✅ Found {len(analysis_result.rag_components)} RAG components")
print(f"✅ Found {len(analysis_result.agentic_patterns)} agentic patterns")
print(f"✅ Found {len(analysis_result.guardrail_mechanisms)} guardrails")
print(f"⚠️  Found {len(analysis_result.security_issues)} security issues")
```

### 4.2 Framework Detection

```python
print("\n🔍 Phase 2: Framework Detection")
detector = FrameworkDetector()
framework_result = detector.detect(code_path)

primary_framework = framework_result.get_primary_framework()
print(f"✅ Primary framework: {primary_framework or 'None detected'}")
print(f"✅ Total frameworks: {len(framework_result.frameworks)}")
print(f"✅ API providers: {len(framework_result.api_providers)}")

# Display framework summary
print("\n" + detector.get_summary())
```

### 4.3 Workflow Extraction

```python
print("\n🔀 Phase 3: Workflow Extraction")
extractor = WorkflowExtractor()
workflow_result = extractor.extract(code_path)

print(f"✅ Extracted {len(workflow_result.workflows)} workflows")
print(f"✅ Found {len(workflow_result.tool_definitions)} tool definitions")
print(f"✅ Found {len(workflow_result.state_machines)} state machines")
```

### 4.4 Documentation Alignment

```python
print("\n📚 Phase 4: Documentation Alignment")

# Check for documentation directories
docs_path = None
for potential_path in ["docs", "documentation"]:
    path = code_path.parent / potential_path
    if path.exists():
        docs_path = path
        break

# Check for design document
design_doc_path = None
for pattern in ["design_doc.md", "DESIGN.md", "architecture.md"]:
    potential_files = list(code_path.parent.rglob(pattern))
    if potential_files:
        design_doc_path = potential_files[0]
        break

aligner = DocAligner()
alignment_result = aligner.analyze(
    code_path=code_path,
    docs_path=docs_path,
    design_doc_path=design_doc_path
)

coverage = alignment_result.get_coverage()
print(f"✅ Documentation coverage: {coverage:.1f}%")
print(f"⚠️  Issues found: {len(alignment_result.issues)}")
```

---

## Step 5: Generate Reports

Create analysis reports in multiple formats:

### 5.1 JSON Report

```python
import json
from datetime import datetime

report_data = {
    "metadata": {
        "project_name": project_name,
        "risk_tier": risk_tier,
        "analysis_date": datetime.utcnow().isoformat(),
        "code_path": str(code_path),
        "analyzer_version": "1.0.0",
    },
    "analysis": analysis_result.to_dict(),
    "frameworks": framework_result.to_dict(),
    "workflows": workflow_result.to_dict(),
    "documentation": alignment_result.to_dict(),
}

# Save JSON report
json_report_path = Path(f"knowledge/reports/dcr_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
json_report_path.parent.mkdir(parents=True, exist_ok=True)

with open(json_report_path, 'w') as f:
    json.dump(report_data, f, indent=2)

print(f"✅ JSON report saved: {json_report_path}")
```

### 5.2 Markdown Report

Create comprehensive markdown report at:
`knowledge/reports/dcr_analysis_YYYYMMDD.md`

```markdown
# Deep Code Review Report
**Project:** {project_name}
**Risk Tier:** {risk_tier}
**Analysis Date:** {date}
**Code Path:** {code_path}

---

## Executive Summary

- **Total Files Analyzed:** {analysis_result.total_files_analyzed}
- **Total Lines of Code:** {analysis_result.total_lines_of_code}
- **Primary Framework:** {primary_framework}
- **Documentation Coverage:** {coverage}%
- **Security Issues:** {security_issue_count} ({critical_count} critical)

---

## 1. LLM API Usage

**Total LLM Calls:** {len(llm_calls)}

| Provider | Count | Models Used |
|----------|-------|-------------|
| OpenAI | {openai_count} | {models} |
| Anthropic | {anthropic_count} | {models} |
| LangChain | {langchain_count} | - |

**Key Findings:**
{for each llm_call:}
- `{call.provider}` at {call.location.to_reference()}
  - Model: {call.model or 'not specified'}
  - Function: `{call.function_name}`

---

## 2. Prompt Templates

**Total Prompt Templates:** {len(prompt_templates)}

{for each template:}
### Template: {template.location.to_reference()}
- **Type:** {template.template_type}
- **Variables:** {', '.join(template.variables)}
- **Preview:** `{template.template_content[:100]}...`

---

## 3. RAG Components

**Total RAG Components:** {len(rag_components)}

| Component Type | Count | Framework |
|----------------|-------|-----------|
| Vector Store | {vector_store_count} | {frameworks} |
| Retriever | {retriever_count} | {frameworks} |
| Embeddings | {embeddings_count} | {frameworks} |
| Chain | {chain_count} | {frameworks} |

**Component Details:**
{for each component:}
- **{component.component_type}** at {component.location.to_reference()}
  - Framework: {component.framework}
  - Details: {component.details}

---

## 4. Agentic Patterns

**Total Agentic Patterns:** {len(agentic_patterns)}

{for each pattern:}
### {pattern.pattern_type.title()} at {pattern.location.to_reference()}
{pattern.details}

---

## 5. Guardrail Mechanisms

**Total Guardrails:** {len(guardrail_mechanisms)}

{if guardrails:}
| Mechanism | Implementation | Location |
|-----------|----------------|----------|
{for each guardrail:}
| {guardrail.mechanism_type} | {guardrail.implementation} | {guardrail.location} |

{else:}
⚠️  **No guardrail mechanisms detected!**

**Recommendation:** Implement safety mechanisms for {risk_tier} risk tier:
- PII detection and redaction
- Content filtering
- Jailbreak prevention
- Output validation

---

## 6. Security Issues

**Total Security Issues:** {len(security_issues)}
- **Critical:** {critical_count}
- **High:** {high_count}
- **Medium:** {medium_count}
- **Low:** {low_count}

{for each critical/high issue:}
### 🚨 {issue.severity.upper()}: {issue.issue_type}
**Location:** {issue.location.to_reference()}

**Description:** {issue.description}

**Recommendation:** {issue.recommendation}

---

## 7. Framework Analysis

**Primary Framework:** {primary_framework or 'None / Custom'}

{for each framework:}
### {framework_name} (v{version})
- **Confidence:** {confidence:.1%}
- **Usage Count:** {usage_count}
- **Components Used:** {len(components_used)}
  - {', '.join(components_used)}
- **Evidence:** {len(evidence)} files

---

## 8. Workflow Analysis

**Total Workflows:** {len(workflows)}

{for each workflow:}
### Workflow: {workflow.name}
- **Type:** {workflow.workflow_type.value}
- **Nodes:** {len(workflow.nodes)}
- **Edges:** {len(workflow.edges)}
- **Tools:** {len(workflow.tools)}
- **Max Depth:** {workflow._calculate_max_depth()}

**Workflow Diagram:**

{workflow.to_mermaid()}

---

## 9. Documentation Alignment

**Coverage:** {coverage:.1f}%
- Functions: {documented_functions}/{total_functions}
- Classes: {documented_classes}/{total_classes}

**Issues:** {len(alignment_issues)}
- High Severity: {high_severity_count}
- Medium Severity: {medium_severity_count}
- Low Severity: {low_severity_count}

{if high severity issues:}
### Critical Documentation Issues

{for each high issue:}
- **{issue.location}**: {issue.description}
  - Fix: {issue.recommendation}

---

## 10. Recommendations

### High Priority
{for risk tier requirements:}
1. {requirement and status}

### Code Quality
1. Improve documentation coverage to ≥{threshold}% (currently {coverage}%)
2. Address {critical_count} critical security issues
3. Add guardrail mechanisms for {risk_tier} risk tier

### Architecture
1. Document agentic workflows with diagrams
2. Create design document for system architecture
3. Map data flow through RAG pipeline

### Testing
{reference validation plan for test requirements}

---

## 11. Validation Plan Impact

Based on this analysis, the validation plan should include:

**Functional Tests:**
- {list specific tests based on detected patterns}

**Safety Tests:**
- {list specific tests based on detected/missing guardrails}

**Performance Tests:**
- {list specific tests based on detected frameworks}

**See:** `/knowledge/project/validation_plan.md` for full test plan

---

**Report End**
```

Write this content to `/knowledge/reports/dcr_analysis_[date].md`.

---

## Step 6: Update Context Ledger

Update the context ledger with analysis results:

```python
from .agent_core.scripts.file_ops import update_context_ledger

def add_dcr_results(ledger):
    # Add system_map section
    ledger["system_map"] = {
        "frameworks": list(framework_result.frameworks.keys()),
        "primary_framework": primary_framework,
        "api_providers": list(framework_result.api_providers.keys()),
        "llm_calls_count": len(analysis_result.llm_calls),
        "rag_components_count": len(analysis_result.rag_components),
        "workflows": [
            {
                "name": wf.name,
                "type": wf.workflow_type.value,
                "nodes": len(wf.nodes),
            }
            for wf in workflow_result.workflows
        ],
        "guardrails": [
            {
                "type": g.mechanism_type,
                "implementation": g.implementation,
                "location": g.location.to_reference(),
            }
            for g in analysis_result.guardrail_mechanisms
        ],
        "security_issues": [
            {
                "severity": issue.severity,
                "type": issue.issue_type,
                "location": issue.location.to_reference(),
            }
            for issue in analysis_result.security_issues
            if issue.severity in ["critical", "high"]
        ],
        "documentation_coverage": alignment_result.get_coverage(),
        "last_analyzed": datetime.utcnow().isoformat(),
    }

    return ledger

updated_ledger = update_context_ledger(add_dcr_results)
```

---

## Step 7: Generate Workflow Diagrams

If workflows were found, save Mermaid diagrams:

```python
if workflow_result.workflows:
    diagrams_dir = Path("knowledge/reports/diagrams")
    diagrams_dir.mkdir(parents=True, exist_ok=True)

    for workflow in workflow_result.workflows:
        diagram_path = diagrams_dir / f"workflow_{workflow.name}.md"
        with open(diagram_path, 'w') as f:
            f.write(f"# Workflow: {workflow.name}\n\n")
            f.write(workflow.to_mermaid())

        print(f"✅ Diagram saved: {diagram_path}")
```

---

## Step 8: Log Activity

Append to `/team_logs/agent/activity.log`:

```
[YYYY-MM-DD HH:MM:SS] [INFO] /aigmv_dcr executed
[YYYY-MM-DD HH:MM:SS] [INFO] Code path: {code_path}
[YYYY-MM-DD HH:MM:SS] [INFO] Files analyzed: {total_files}
[YYYY-MM-DD HH:MM:SS] [INFO] Primary framework: {primary_framework}
[YYYY-MM-DD HH:MM:SS] [INFO] LLM calls: {llm_calls_count}
[YYYY-MM-DD HH:MM:SS] [INFO] Workflows: {workflows_count}
[YYYY-MM-DD HH:MM:SS] [INFO] Security issues: {security_issues_count} ({critical_count} critical)
[YYYY-MM-DD HH:MM:SS] [INFO] Documentation coverage: {coverage}%
[YYYY-MM-DD HH:MM:SS] [INFO] Reports saved to knowledge/reports/
[YYYY-MM-DD HH:MM:SS] [INFO] Context ledger updated
```

---

## Step 9: Report to User

Tell the user:

```
✅ **Deep Code Review Complete!**

**Analysis Summary:**
📊 Files Analyzed: {total_files}
📏 Lines of Code: {total_loc}
🔧 Primary Framework: {primary_framework}

**Findings:**
🤖 LLM Calls: {llm_calls_count}
📝 Prompt Templates: {prompt_templates_count}
🔍 RAG Components: {rag_components_count}
🔀 Workflows: {workflows_count}
🛡️  Guardrails: {guardrails_count}
⚠️  Security Issues: {security_issues_count} ({critical_count} critical, {high_count} high)
📚 Doc Coverage: {coverage}%

---

{if critical security issues:}
🚨 **CRITICAL SECURITY ISSUES FOUND!**

{for each critical issue:}
- {issue.issue_type} at {issue.location.to_reference()}
  {issue.description}

**Action Required:** Address these issues before proceeding with validation!

---

{if no guardrails and risk_tier == High:}
⚠️  **WARNING: No guardrail mechanisms detected!**

For High Risk projects, the following safety mechanisms are REQUIRED:
- PII detection and redaction
- Content filtering/moderation
- Jailbreak prevention
- Output validation

**Action Required:** Implement guardrails before validation sign-off.

---

{if doc coverage < threshold:}
⚠️  **Low Documentation Coverage ({coverage}%)**

Target coverage for {risk_tier} risk: ≥{threshold}%

**Action Required:** Add docstrings to public APIs and create missing documentation.

---

**Reports Generated:**
📄 Markdown Report: {markdown_report_path}
📊 JSON Report: {json_report_path}
{if diagrams:}
📈 Workflow Diagrams: knowledge/reports/diagrams/

**Context Ledger Updated:**
✅ System map added to `.agent_core/context_ledger.json`

**Next Steps:**
1. Review the detailed report: {markdown_report_path}
2. {if critical issues:} Address critical security issues
3. {if no guardrails and high risk:} Implement required guardrails
4. {if low coverage:} Improve documentation coverage
5. Update validation plan based on findings
6. Begin validation testing

**Quick Actions:**
- View report: I can summarize key findings
- View workflow diagram: I can show you the Mermaid diagrams
- Generate action items: I can create a task list from findings

Need help with any of these? Just ask!
```

---

## Error Handling

### If code path doesn't exist:
```
❌ Code path not found: {code_path}

Please check the path and try again. Common locations:
- /dev_code/
- ./src/
- ./app/

Or provide the full path to your codebase.
```

### If analysis fails:
```
❌ Analysis failed: {error}

Common issues:
- Syntax errors in code files
- Permission denied
- Out of memory (very large codebase)

Troubleshooting:
1. Check for syntax errors: python -m py_compile {file}
2. Check permissions: ls -la {code_path}
3. Try analyzing a smaller directory first

Need help debugging? I can assist.
```

### If no Python files found:
```
⚠️  No Python files found in {code_path}

This analyzer currently supports Python codebases only.

Supported:
- Python (.py files)

Coming soon:
- JavaScript/TypeScript
- Java
- C#

Is your code in a different directory? Please provide the correct path.
```

---

## Integration Points

This command integrates with:
- **Context Ledger**: Updates system_map with analysis results
- **Validation Plan**: Findings inform test requirements
- **Gap Analysis** (`policy-analysis` skill): Security/guardrail gaps
- **MVR Generation** (`/aigmv_generate_mvr`): Evidence from code analysis
- **Notebook UI**: Visualizes workflow diagrams and system map

---

## Performance Notes

- **Small codebases** (< 1000 LOC): ~30 seconds
- **Medium codebases** (1K-10K LOC): 1-3 minutes
- **Large codebases** (10K-100K LOC): 5-10 minutes
- **Very large codebases** (> 100K LOC): 10-30 minutes

For very large codebases, consider analyzing specific subdirectories first.

---

**Remember:** This analysis identifies patterns and potential issues, but human review is essential for validation sign-off!
