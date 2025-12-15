"""
Code Analyzer - AST-based analysis for GenAI codebases

Performs deep static analysis of Python code to identify:
- LLM API calls and patterns
- Prompt templates and construction
- RAG pipeline components
- Agentic workflow patterns
- Safety mechanisms (guardrails, PII detection)
- Security vulnerabilities
"""

import ast
import logging
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from collections import defaultdict

logger = logging.getLogger(__name__)


@dataclass
class CodeLocation:
    """Location of a code element"""
    file_path: str
    line_number: int
    col_offset: int = 0
    end_line: Optional[int] = None

    def to_reference(self) -> str:
        """Format as file:line reference"""
        return f"{self.file_path}:{self.line_number}"


@dataclass
class LLMCall:
    """Represents an LLM API call"""
    location: CodeLocation
    provider: str  # "openai", "anthropic", "huggingface", etc.
    model: Optional[str] = None
    function_name: str = ""  # "chat.completions.create", "messages.create", etc.
    parameters: Dict[str, Any] = field(default_factory=dict)
    context: str = ""  # Surrounding code context


@dataclass
class PromptTemplate:
    """Represents a prompt template"""
    location: CodeLocation
    template_type: str  # "f-string", "format", "PromptTemplate", "ChatPromptTemplate"
    template_content: str
    variables: List[str] = field(default_factory=list)
    context: str = ""


@dataclass
class RAGComponent:
    """Represents a RAG pipeline component"""
    location: CodeLocation
    component_type: str  # "retriever", "embeddings", "vector_store", "chain"
    framework: str  # "langchain", "llamaindex", "custom"
    details: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AgenticPattern:
    """Represents an agentic workflow pattern"""
    location: CodeLocation
    pattern_type: str  # "tool_use", "reasoning_loop", "state_machine", "multi_agent"
    details: Dict[str, Any] = field(default_factory=dict)


@dataclass
class GuardrailMechanism:
    """Represents a safety/guardrail mechanism"""
    location: CodeLocation
    mechanism_type: str  # "pii_detection", "content_filter", "jailbreak_prevention"
    implementation: str  # "custom", "nemo_guardrails", "llama_guard", etc.
    details: Dict[str, Any] = field(default_factory=dict)


@dataclass
class SecurityIssue:
    """Represents a potential security issue"""
    location: CodeLocation
    severity: str  # "critical", "high", "medium", "low"
    issue_type: str  # "prompt_injection", "insecure_api_key", "unsafe_eval", etc.
    description: str
    recommendation: str


@dataclass
class AnalysisResult:
    """Complete analysis result for a codebase"""
    llm_calls: List[LLMCall] = field(default_factory=list)
    prompt_templates: List[PromptTemplate] = field(default_factory=list)
    rag_components: List[RAGComponent] = field(default_factory=list)
    agentic_patterns: List[AgenticPattern] = field(default_factory=list)
    guardrail_mechanisms: List[GuardrailMechanism] = field(default_factory=list)
    security_issues: List[SecurityIssue] = field(default_factory=list)

    # Summary statistics
    total_files_analyzed: int = 0
    total_lines_of_code: int = 0
    frameworks_detected: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization"""
        return {
            "llm_calls": [
                {
                    "location": call.location.to_reference(),
                    "provider": call.provider,
                    "model": call.model,
                    "function_name": call.function_name,
                }
                for call in self.llm_calls
            ],
            "prompt_templates": [
                {
                    "location": tmpl.location.to_reference(),
                    "type": tmpl.template_type,
                    "variables": tmpl.variables,
                }
                for tmpl in self.prompt_templates
            ],
            "rag_components": [
                {
                    "location": comp.location.to_reference(),
                    "type": comp.component_type,
                    "framework": comp.framework,
                }
                for comp in self.rag_components
            ],
            "agentic_patterns": [
                {
                    "location": pattern.location.to_reference(),
                    "type": pattern.pattern_type,
                }
                for pattern in self.agentic_patterns
            ],
            "guardrail_mechanisms": [
                {
                    "location": mech.location.to_reference(),
                    "type": mech.mechanism_type,
                    "implementation": mech.implementation,
                }
                for mech in self.guardrail_mechanisms
            ],
            "security_issues": [
                {
                    "location": issue.location.to_reference(),
                    "severity": issue.severity,
                    "type": issue.issue_type,
                    "description": issue.description,
                }
                for issue in self.security_issues
            ],
            "summary": {
                "total_files": self.total_files_analyzed,
                "total_loc": self.total_lines_of_code,
                "frameworks": self.frameworks_detected,
                "llm_calls_count": len(self.llm_calls),
                "prompt_templates_count": len(self.prompt_templates),
                "rag_components_count": len(self.rag_components),
                "agentic_patterns_count": len(self.agentic_patterns),
                "guardrails_count": len(self.guardrail_mechanisms),
                "security_issues_count": len(self.security_issues),
            }
        }


class CodeAnalyzer(ast.NodeVisitor):
    """
    AST-based analyzer for GenAI code patterns

    Usage:
        analyzer = CodeAnalyzer()
        result = analyzer.analyze_directory(Path("/path/to/code"))

        # Access findings
        for call in result.llm_calls:
            print(f"LLM call at {call.location.to_reference()}")
    """

    def __init__(self):
        self.current_file: Optional[Path] = None
        self.current_tree: Optional[ast.AST] = None
        self.current_source: str = ""

        # Accumulate findings across all files
        self.result = AnalysisResult()

        # Track imports to understand context
        self.imports: Dict[str, str] = {}  # alias -> module

    def analyze_directory(self, root_path: Path) -> AnalysisResult:
        """
        Analyze all Python files in a directory

        Args:
            root_path: Root directory to analyze

        Returns:
            AnalysisResult with all findings
        """
        logger.info(f"Analyzing directory: {root_path}")

        python_files = list(root_path.rglob("*.py"))
        self.result.total_files_analyzed = len(python_files)

        for file_path in python_files:
            try:
                self.analyze_file(file_path)
            except Exception as e:
                logger.error(f"Failed to analyze {file_path}: {e}")

        logger.info(f"Analysis complete: {len(python_files)} files analyzed")
        return self.result

    def analyze_file(self, file_path: Path) -> None:
        """Analyze a single Python file"""
        self.current_file = file_path
        self.imports = {}

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                self.current_source = f.read()

            # Count lines of code (non-empty, non-comment)
            loc = sum(
                1 for line in self.current_source.split('\n')
                if line.strip() and not line.strip().startswith('#')
            )
            self.result.total_lines_of_code += loc

            # Parse AST
            self.current_tree = ast.parse(self.current_source, filename=str(file_path))

            # Visit all nodes
            self.visit(self.current_tree)

        except SyntaxError as e:
            logger.warning(f"Syntax error in {file_path}: {e}")
        except Exception as e:
            logger.error(f"Error analyzing {file_path}: {e}")

    def _create_location(self, node: ast.AST) -> CodeLocation:
        """Create CodeLocation from AST node"""
        return CodeLocation(
            file_path=str(self.current_file),
            line_number=node.lineno,
            col_offset=node.col_offset,
            end_line=getattr(node, 'end_lineno', None)
        )

    def _get_node_source(self, node: ast.AST) -> str:
        """Extract source code for a node"""
        try:
            return ast.get_source_segment(self.current_source, node) or ""
        except:
            return ""

    # ===== AST Visitor Methods =====

    def visit_Import(self, node: ast.Import) -> None:
        """Track import statements"""
        for alias in node.names:
            name = alias.asname if alias.asname else alias.name
            self.imports[name] = alias.name
        self.generic_visit(node)

    def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
        """Track from...import statements"""
        module = node.module or ""
        for alias in node.names:
            name = alias.asname if alias.asname else alias.name
            self.imports[name] = f"{module}.{alias.name}"
        self.generic_visit(node)

    def visit_Call(self, node: ast.Call) -> None:
        """Analyze function calls"""
        # Check for LLM API calls
        self._check_llm_call(node)

        # Check for RAG components
        self._check_rag_component(node)

        # Check for guardrail calls
        self._check_guardrail(node)

        # Check for security issues
        self._check_security_issue(node)

        self.generic_visit(node)

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        """Analyze function definitions for agentic patterns"""
        self._check_agentic_pattern(node)
        self.generic_visit(node)

    def visit_JoinedStr(self, node: ast.JoinedStr) -> None:
        """Analyze f-strings for prompt templates"""
        self._check_prompt_template(node)
        self.generic_visit(node)

    # ===== Pattern Detection Methods =====

    def _check_llm_call(self, node: ast.Call) -> None:
        """Detect LLM API calls"""
        func_name = self._get_full_function_name(node.func)

        # OpenAI patterns
        if any(pattern in func_name for pattern in [
            "openai.chat.completions.create",
            "openai.completions.create",
            "client.chat.completions",
        ]):
            model = self._extract_kwarg(node, "model")
            self.result.llm_calls.append(LLMCall(
                location=self._create_location(node),
                provider="openai",
                model=model,
                function_name=func_name,
                parameters=self._extract_call_params(node),
                context=self._get_node_source(node),
            ))
            if "openai" not in self.result.frameworks_detected:
                self.result.frameworks_detected.append("openai")

        # Anthropic patterns
        elif any(pattern in func_name for pattern in [
            "anthropic.messages.create",
            "client.messages.create",
            "claude",
        ]):
            model = self._extract_kwarg(node, "model")
            self.result.llm_calls.append(LLMCall(
                location=self._create_location(node),
                provider="anthropic",
                model=model,
                function_name=func_name,
                parameters=self._extract_call_params(node),
                context=self._get_node_source(node),
            ))
            if "anthropic" not in self.result.frameworks_detected:
                self.result.frameworks_detected.append("anthropic")

        # LangChain patterns
        elif any(pattern in func_name for pattern in [
            "LLMChain",
            "ChatOpenAI",
            "ChatAnthropic",
            ".invoke",
            ".run",
        ]) and any(lc in str(self.imports.values()) for lc in ["langchain", "langchain_"]):
            self.result.llm_calls.append(LLMCall(
                location=self._create_location(node),
                provider="langchain",
                function_name=func_name,
                parameters=self._extract_call_params(node),
                context=self._get_node_source(node),
            ))
            if "langchain" not in self.result.frameworks_detected:
                self.result.frameworks_detected.append("langchain")

    def _check_prompt_template(self, node: ast.JoinedStr) -> None:
        """Detect prompt templates in f-strings"""
        # Extract variables from f-string
        variables = []
        for value in node.values:
            if isinstance(value, ast.FormattedValue):
                var_name = self._get_node_source(value.value)
                variables.append(var_name)

        # Only consider it a prompt if it has variables and is reasonably long
        content = self._get_node_source(node)
        if variables and len(content) > 50:
            self.result.prompt_templates.append(PromptTemplate(
                location=self._create_location(node),
                template_type="f-string",
                template_content=content[:200],  # Truncate for storage
                variables=variables,
                context=self._get_node_source(node),
            ))

    def _check_rag_component(self, node: ast.Call) -> None:
        """Detect RAG pipeline components"""
        func_name = self._get_full_function_name(node.func)

        # LangChain RAG patterns
        if any(pattern in func_name for pattern in [
            "VectorStore", "Chroma", "FAISS", "Pinecone",
            "Retriever", "RetrievalQA",
            "Embeddings", "OpenAIEmbeddings",
        ]):
            component_type = self._infer_rag_component_type(func_name)
            self.result.rag_components.append(RAGComponent(
                location=self._create_location(node),
                component_type=component_type,
                framework="langchain",
                details={"function": func_name},
            ))
            if "langchain" not in self.result.frameworks_detected:
                self.result.frameworks_detected.append("langchain")

    def _check_agentic_pattern(self, node: ast.FunctionDef) -> None:
        """Detect agentic workflow patterns in functions"""
        source = self._get_node_source(node)

        # Check for reasoning loops (while/for + LLM call)
        has_loop = any(isinstance(n, (ast.While, ast.For)) for n in ast.walk(node))
        has_llm_call = any(
            isinstance(n, ast.Call) and "llm" in self._get_full_function_name(n.func).lower()
            for n in ast.walk(node)
        )

        if has_loop and has_llm_call:
            self.result.agentic_patterns.append(AgenticPattern(
                location=self._create_location(node),
                pattern_type="reasoning_loop",
                details={"function_name": node.name},
            ))

        # Check for tool definitions
        if any(keyword in source.lower() for keyword in ["tool", "function_call", "tool_choice"]):
            self.result.agentic_patterns.append(AgenticPattern(
                location=self._create_location(node),
                pattern_type="tool_use",
                details={"function_name": node.name},
            ))

    def _check_guardrail(self, node: ast.Call) -> None:
        """Detect guardrail mechanisms"""
        func_name = self._get_full_function_name(node.func)

        # PII detection patterns
        if any(pattern in func_name.lower() for pattern in [
            "pii", "detect_pii", "redact", "anonymize"
        ]):
            self.result.guardrail_mechanisms.append(GuardrailMechanism(
                location=self._create_location(node),
                mechanism_type="pii_detection",
                implementation="custom" if "custom" in func_name else "library",
                details={"function": func_name},
            ))

        # Content filtering
        if any(pattern in func_name.lower() for pattern in [
            "filter", "moderate", "safety", "content_policy"
        ]):
            self.result.guardrail_mechanisms.append(GuardrailMechanism(
                location=self._create_location(node),
                mechanism_type="content_filter",
                implementation="custom",
                details={"function": func_name},
            ))

    def _check_security_issue(self, node: ast.Call) -> None:
        """Detect potential security issues"""
        func_name = self._get_full_function_name(node.func)

        # Unsafe eval/exec
        if func_name in ["eval", "exec"]:
            self.result.security_issues.append(SecurityIssue(
                location=self._create_location(node),
                severity="high",
                issue_type="unsafe_eval",
                description=f"Use of {func_name}() can execute arbitrary code",
                recommendation="Avoid eval/exec. Use ast.literal_eval for safe evaluation.",
            ))

        # Hardcoded API keys (check string arguments)
        for arg in node.args + [kw.value for kw in node.keywords]:
            if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
                if any(pattern in arg.value for pattern in ["sk-", "api_key", "secret"]):
                    if len(arg.value) > 20:  # Likely an actual key
                        self.result.security_issues.append(SecurityIssue(
                            location=self._create_location(node),
                            severity="critical",
                            issue_type="hardcoded_secret",
                            description="Possible hardcoded API key or secret",
                            recommendation="Use environment variables or secure key management.",
                        ))

    # ===== Helper Methods =====

    def _get_full_function_name(self, node: ast.AST) -> str:
        """Get full dotted name of a function call"""
        if isinstance(node, ast.Name):
            return node.id
        elif isinstance(node, ast.Attribute):
            base = self._get_full_function_name(node.value)
            return f"{base}.{node.attr}"
        elif isinstance(node, ast.Call):
            return self._get_full_function_name(node.func)
        return ""

    def _extract_kwarg(self, node: ast.Call, key: str) -> Optional[str]:
        """Extract a keyword argument value"""
        for kw in node.keywords:
            if kw.arg == key:
                if isinstance(kw.value, ast.Constant):
                    return str(kw.value.value)
        return None

    def _extract_call_params(self, node: ast.Call) -> Dict[str, Any]:
        """Extract call parameters"""
        params = {}
        for kw in node.keywords:
            if isinstance(kw.value, ast.Constant):
                params[kw.arg] = kw.value.value
        return params

    def _infer_rag_component_type(self, func_name: str) -> str:
        """Infer RAG component type from function name"""
        if any(x in func_name for x in ["VectorStore", "Chroma", "FAISS", "Pinecone"]):
            return "vector_store"
        elif "Retriever" in func_name:
            return "retriever"
        elif "Embedding" in func_name:
            return "embeddings"
        elif "Chain" in func_name or "QA" in func_name:
            return "chain"
        return "unknown"
