"""
Test script for Deep Code Reviewer analysis
"""

import sys
import json
from pathlib import Path
from datetime import datetime

# Add plugin path
sys.path.insert(0, "tools/plugins/aigmv_dcr")

from analyzer import CodeAnalyzer
from framework_detector import FrameworkDetector
from workflow_extractor import WorkflowExtractor
from doc_aligner import DocAligner

def main():
    code_path = Path("D:/Project/ProjectCompanion/dev_code/ChatEval")

    print("=" * 60)
    print("DEEP CODE REVIEW - ChatEval Analysis")
    print("=" * 60)
    print(f"\nCode Path: {code_path}")
    print(f"Analysis Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

    # Phase 1: AST Analysis
    print("Phase 1: AST Analysis")
    print("-" * 60)
    analyzer = CodeAnalyzer()
    analysis_result = analyzer.analyze_directory(code_path)

    print(f"[OK] Files Analyzed: {analysis_result.total_files_analyzed}")
    print(f"[OK] Lines of Code: {analysis_result.total_lines_of_code}")
    print(f"[OK] LLM Calls: {len(analysis_result.llm_calls)}")
    print(f"[OK] Prompt Templates: {len(analysis_result.prompt_templates)}")
    print(f"[OK] RAG Components: {len(analysis_result.rag_components)}")
    print(f"[OK] Agentic Patterns: {len(analysis_result.agentic_patterns)}")
    print(f"[OK] Guardrails: {len(analysis_result.guardrail_mechanisms)}")
    print(f"[!!] Security Issues: {len(analysis_result.security_issues)}")

    # Show LLM call details
    if analysis_result.llm_calls:
        print("\nLLM Calls Found:")
        for i, call in enumerate(analysis_result.llm_calls[:5], 1):
            print(f"  {i}. {call.provider} at {call.location.to_reference()}")
            if call.model:
                print(f"     Model: {call.model}")

    # Show security issues
    if analysis_result.security_issues:
        print("\nSecurity Issues:")
        for issue in analysis_result.security_issues[:5]:
            print(f"  - {issue.severity.upper()}: {issue.issue_type}")
            print(f"    Location: {issue.location.to_reference()}")
            print(f"    Description: {issue.description}")

    # Phase 2: Framework Detection
    print("\n\nPhase 2: Framework Detection")
    print("-" * 60)
    detector = FrameworkDetector()
    framework_result = detector.detect(code_path)

    primary_framework = framework_result.get_primary_framework()
    print(f"[OK] Primary Framework: {primary_framework or 'None detected'}")
    print(f"[OK] Total Frameworks: {len(framework_result.frameworks)}")
    print(f"[OK] API Providers: {len(framework_result.api_providers)}")

    print("\n" + detector.get_summary())

    # Phase 3: Workflow Extraction
    print("\n\nPhase 3: Workflow Extraction")
    print("-" * 60)
    extractor = WorkflowExtractor()
    workflow_result = extractor.extract(code_path)

    print(f"[OK] Workflows: {len(workflow_result.workflows)}")
    print(f"[OK] Tool Definitions: {len(workflow_result.tool_definitions)}")
    print(f"[OK] State Machines: {len(workflow_result.state_machines)}")

    if workflow_result.workflows:
        print("\nWorkflows Found:")
        for wf in workflow_result.workflows[:3]:
            print(f"  - {wf.name} ({wf.workflow_type.value})")
            print(f"    Nodes: {len(wf.nodes)}, Edges: {len(wf.edges)}")

    if workflow_result.tool_definitions:
        print("\nTool Definitions:")
        for tool_name in list(workflow_result.tool_definitions.keys())[:5]:
            print(f"  - {tool_name}")

    # Phase 4: Documentation Alignment
    print("\n\nPhase 4: Documentation Alignment")
    print("-" * 60)

    # Check for docs
    docs_path = code_path / "docs"
    if not docs_path.exists():
        docs_path = None

    aligner = DocAligner()
    alignment_result = aligner.analyze(
        code_path=code_path,
        docs_path=docs_path,
    )

    coverage = alignment_result.get_coverage()
    print(f"[OK] Documentation Coverage: {coverage:.1f}%")
    print(f"[OK] Total Functions: {alignment_result.total_functions}")
    print(f"[OK] Documented Functions: {alignment_result.documented_functions}")
    print(f"[OK] Total Classes: {alignment_result.total_classes}")
    print(f"[OK] Documented Classes: {alignment_result.documented_classes}")
    print(f"[!!] Issues Found: {len(alignment_result.issues)}")

    # Show high severity issues
    high_issues = [i for i in alignment_result.issues if i.severity == "high"]
    if high_issues:
        print(f"\n[!!] High Severity Documentation Issues: {len(high_issues)}")
        for issue in high_issues[:3]:
            print(f"  - {issue.description}")

    # Save JSON Report
    print("\n\nGenerating Reports...")
    print("-" * 60)

    report_data = {
        "metadata": {
            "project_name": "ChatEval Test Analysis",
            "risk_tier": "Medium",
            "analysis_date": datetime.now().isoformat(),
            "code_path": str(code_path),
            "analyzer_version": "1.0.0",
        },
        "analysis": analysis_result.to_dict(),
        "frameworks": framework_result.to_dict(),
        "workflows": workflow_result.to_dict(),
        "documentation": alignment_result.to_dict(),
    }

    # Ensure output directory exists
    output_dir = Path("knowledge/reports")
    output_dir.mkdir(parents=True, exist_ok=True)

    # Save JSON report
    json_report_path = output_dir / f"dcr_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(json_report_path, 'w') as f:
        json.dump(report_data, f, indent=2)

    print(f"[OK] JSON report saved: {json_report_path}")

    # Generate workflow diagrams
    if workflow_result.workflows:
        diagrams_dir = output_dir / "diagrams"
        diagrams_dir.mkdir(parents=True, exist_ok=True)

        for workflow in workflow_result.workflows[:3]:  # Limit to first 3
            diagram_path = diagrams_dir / f"workflow_{workflow.name}.md"
            with open(diagram_path, 'w') as f:
                f.write(f"# Workflow: {workflow.name}\n\n")
                f.write(workflow.to_mermaid())
            print(f"[OK] Diagram saved: {diagram_path}")

    # Summary
    print("\n" + "=" * 60)
    print("ANALYSIS COMPLETE")
    print("=" * 60)
    print(f"\nSummary:")
    print(f"  - Files: {analysis_result.total_files_analyzed}")
    print(f"  - LOC: {analysis_result.total_lines_of_code:,}")
    print(f"  - Frameworks: {len(framework_result.frameworks)}")
    print(f"  - LLM Calls: {len(analysis_result.llm_calls)}")
    print(f"  - Workflows: {len(workflow_result.workflows)}")
    print(f"  - Doc Coverage: {coverage:.1f}%")
    print(f"  - Security Issues: {len(analysis_result.security_issues)}")
    print(f"\nReport: {json_report_path}")

    return 0

if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
