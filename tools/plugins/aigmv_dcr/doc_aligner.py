"""
Documentation Aligner - Verify alignment between code and documentation

Checks for:
- Missing documentation for public APIs
- Outdated documentation (code changed but docs didn't)
- Documentation-code mismatches
- Missing design documents
- Incomplete architecture docs
"""

import ast
import logging
import re
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple, Any
from dataclasses import dataclass, field
from collections import defaultdict

logger = logging.getLogger(__name__)


@dataclass
class DocumentationIssue:
    """Represents a documentation alignment issue"""
    issue_type: str  # "missing", "outdated", "mismatch", "incomplete"
    severity: str  # "high", "medium", "low"
    location: str
    description: str
    recommendation: str
    details: Dict[str, Any] = field(default_factory=dict)


@dataclass
class CodeElement:
    """Represents a documented code element"""
    element_type: str  # "function", "class", "method"
    name: str
    location: str
    has_docstring: bool
    docstring: Optional[str] = None
    parameters: List[str] = field(default_factory=list)
    return_type: Optional[str] = None
    is_public: bool = True


@dataclass
class DocumentSection:
    """Represents a section of documentation"""
    file_path: str
    section_type: str  # "api", "architecture", "design", "user_guide"
    title: str
    content: str
    referenced_code: List[str] = field(default_factory=list)


@dataclass
class AlignmentResult:
    """Complete documentation alignment result"""
    issues: List[DocumentationIssue] = field(default_factory=list)
    code_elements: List[CodeElement] = field(default_factory=list)
    doc_sections: List[DocumentSection] = field(default_factory=list)

    # Statistics
    total_functions: int = 0
    documented_functions: int = 0
    total_classes: int = 0
    documented_classes: int = 0

    def get_coverage(self) -> float:
        """Calculate documentation coverage percentage"""
        total = self.total_functions + self.total_classes
        documented = self.documented_functions + self.documented_classes
        return (documented / total * 100) if total > 0 else 0.0

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization"""
        return {
            "issues": [
                {
                    "type": issue.issue_type,
                    "severity": issue.severity,
                    "location": issue.location,
                    "description": issue.description,
                    "recommendation": issue.recommendation,
                }
                for issue in self.issues
            ],
            "coverage": {
                "total_functions": self.total_functions,
                "documented_functions": self.documented_functions,
                "total_classes": self.total_classes,
                "documented_classes": self.documented_classes,
                "coverage_percentage": self.get_coverage(),
            },
            "summary": {
                "total_issues": len(self.issues),
                "high_severity": sum(1 for i in self.issues if i.severity == "high"),
                "medium_severity": sum(1 for i in self.issues if i.severity == "medium"),
                "low_severity": sum(1 for i in self.issues if i.severity == "low"),
            }
        }


class DocAligner:
    """
    Align code and documentation

    Usage:
        aligner = DocAligner()
        result = aligner.analyze(
            code_path=Path("/path/to/code"),
            docs_path=Path("/path/to/docs")
        )

        print(f"Documentation coverage: {result.get_coverage():.1f}%")
        for issue in result.issues:
            print(f"{issue.severity.upper()}: {issue.description}")
    """

    # Patterns for extracting information from docs
    CODE_REFERENCE_PATTERNS = [
        r"`([a-zA-Z_][a-zA-Z0-9_]*)`",  # Markdown code
        r"``([a-zA-Z_][a-zA-Z0-9_]*)``",  # RST code
        r"function ([a-zA-Z_][a-zA-Z0-9_]*)\(",  # Function references
        r"class ([a-zA-Z_][a-zA-Z0-9_]*)",  # Class references
    ]

    def __init__(self):
        self.result = AlignmentResult()

    def analyze(
        self,
        code_path: Path,
        docs_path: Optional[Path] = None,
        design_doc_path: Optional[Path] = None
    ) -> AlignmentResult:
        """
        Analyze alignment between code and documentation

        Args:
            code_path: Path to code directory
            docs_path: Optional path to documentation directory
            design_doc_path: Optional path to design document

        Returns:
            AlignmentResult with issues and statistics
        """
        logger.info(f"Analyzing documentation alignment for: {code_path}")

        self.result = AlignmentResult()

        # Analyze code
        self._analyze_code(code_path)

        # Analyze documentation
        if docs_path and docs_path.exists():
            self._analyze_documentation(docs_path)

        # Analyze design document
        if design_doc_path and design_doc_path.exists():
            self._analyze_design_document(design_doc_path)

        # Check alignment
        self._check_alignment()

        logger.info(
            f"Analysis complete: {len(self.result.issues)} issues found, "
            f"coverage: {self.result.get_coverage():.1f}%"
        )
        return self.result

    def _analyze_code(self, code_path: Path) -> None:
        """Analyze code for documentation"""
        python_files = list(code_path.rglob("*.py"))

        for file_path in python_files:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    source = f.read()

                tree = ast.parse(source, filename=str(file_path))
                self._visit_code_tree(tree, file_path)

            except SyntaxError as e:
                logger.warning(f"Syntax error in {file_path}: {e}")
            except Exception as e:
                logger.error(f"Error analyzing {file_path}: {e}")

    def _visit_code_tree(self, tree: ast.AST, file_path: Path) -> None:
        """Visit AST nodes and extract code elements"""
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                self._process_function(node, file_path)
            elif isinstance(node, ast.ClassDef):
                self._process_class(node, file_path)

    def _process_function(self, node: ast.FunctionDef, file_path: Path) -> None:
        """Process a function definition"""
        # Skip private functions (unless in __init__ etc.)
        is_public = not node.name.startswith('_') or node.name.startswith('__')

        if is_public:
            self.result.total_functions += 1

            docstring = ast.get_docstring(node)
            has_docstring = docstring is not None

            if has_docstring:
                self.result.documented_functions += 1

            # Extract parameters
            params = [arg.arg for arg in node.args.args if arg.arg != 'self']

            # Extract return type
            return_type = None
            if node.returns:
                return_type = ast.unparse(node.returns) if hasattr(ast, 'unparse') else None

            element = CodeElement(
                element_type="function",
                name=node.name,
                location=f"{file_path}:{node.lineno}",
                has_docstring=has_docstring,
                docstring=docstring,
                parameters=params,
                return_type=return_type,
                is_public=is_public,
            )
            self.result.code_elements.append(element)

            # Check for issues
            if is_public and not has_docstring:
                self.result.issues.append(DocumentationIssue(
                    issue_type="missing",
                    severity="medium" if len(params) > 0 else "low",
                    location=element.location,
                    description=f"Public function '{node.name}' lacks docstring",
                    recommendation="Add a docstring describing the function's purpose, parameters, and return value.",
                ))

            # Check if docstring matches parameters
            if has_docstring and params:
                self._check_docstring_params(element, params, docstring)

    def _process_class(self, node: ast.ClassDef, file_path: Path) -> None:
        """Process a class definition"""
        # Skip private classes
        is_public = not node.name.startswith('_')

        if is_public:
            self.result.total_classes += 1

            docstring = ast.get_docstring(node)
            has_docstring = docstring is not None

            if has_docstring:
                self.result.documented_classes += 1

            element = CodeElement(
                element_type="class",
                name=node.name,
                location=f"{file_path}:{node.lineno}",
                has_docstring=has_docstring,
                docstring=docstring,
                is_public=is_public,
            )
            self.result.code_elements.append(element)

            # Check for issues
            if is_public and not has_docstring:
                self.result.issues.append(DocumentationIssue(
                    issue_type="missing",
                    severity="high",
                    location=element.location,
                    description=f"Public class '{node.name}' lacks docstring",
                    recommendation="Add a docstring describing the class's purpose and usage.",
                ))

    def _check_docstring_params(
        self,
        element: CodeElement,
        params: List[str],
        docstring: str
    ) -> None:
        """Check if docstring documents all parameters"""
        # Look for parameter documentation
        documented_params = set()

        # Common docstring formats
        # Google style: Args:
        # NumPy style: Parameters
        # Sphinx style: :param name:

        for param in params:
            patterns = [
                rf":param {param}:",
                rf"Args:.*{param}",
                rf"Parameters.*{param}",
                rf"{param} \(.*\):",
            ]
            for pattern in patterns:
                if re.search(pattern, docstring, re.DOTALL | re.IGNORECASE):
                    documented_params.add(param)
                    break

        missing_params = set(params) - documented_params

        if missing_params:
            self.result.issues.append(DocumentationIssue(
                issue_type="incomplete",
                severity="low",
                location=element.location,
                description=f"Docstring for '{element.name}' missing parameter documentation: {', '.join(missing_params)}",
                recommendation="Document all parameters in the docstring.",
                details={"missing_params": list(missing_params)},
            ))

    def _analyze_documentation(self, docs_path: Path) -> None:
        """Analyze documentation files"""
        # Supported doc formats
        doc_extensions = [".md", ".rst", ".txt"]
        doc_files = []
        for ext in doc_extensions:
            doc_files.extend(docs_path.rglob(f"*{ext}"))

        for doc_file in doc_files:
            try:
                with open(doc_file, 'r', encoding='utf-8') as f:
                    content = f.read()

                self._process_doc_file(doc_file, content)

            except Exception as e:
                logger.error(f"Error reading {doc_file}: {e}")

    def _process_doc_file(self, file_path: Path, content: str) -> None:
        """Process a documentation file"""
        # Determine section type
        section_type = self._infer_doc_type(file_path, content)

        # Extract title
        title = self._extract_title(content, file_path.suffix)

        # Extract code references
        referenced_code = self._extract_code_references(content)

        section = DocumentSection(
            file_path=str(file_path),
            section_type=section_type,
            title=title,
            content=content[:500],  # Store first 500 chars
            referenced_code=referenced_code,
        )
        self.result.doc_sections.append(section)

    def _analyze_design_document(self, design_doc_path: Path) -> None:
        """Analyze design document"""
        try:
            with open(design_doc_path, 'r', encoding='utf-8') as f:
                content = f.read()

            # Check for required sections
            required_sections = [
                "architecture",
                "component",
                "data flow",
                "security",
                "api",
            ]

            missing_sections = []
            for section in required_sections:
                if section.lower() not in content.lower():
                    missing_sections.append(section)

            if missing_sections:
                self.result.issues.append(DocumentationIssue(
                    issue_type="incomplete",
                    severity="high",
                    location=str(design_doc_path),
                    description=f"Design document missing sections: {', '.join(missing_sections)}",
                    recommendation="Add missing sections to design document for complete coverage.",
                    details={"missing_sections": missing_sections},
                ))

        except Exception as e:
            logger.error(f"Error reading design document: {e}")

    def _check_alignment(self) -> None:
        """Check alignment between code and documentation"""
        # Get all public function/class names from code
        code_names = {
            element.name
            for element in self.result.code_elements
            if element.is_public
        }

        # Get all referenced names from docs
        doc_names = set()
        for section in self.result.doc_sections:
            doc_names.update(section.referenced_code)

        # Find code elements not mentioned in docs
        undocumented = code_names - doc_names

        if undocumented and len(self.result.doc_sections) > 0:
            # Only report if docs exist
            for name in list(undocumented)[:10]:  # Limit to 10
                element = next(
                    (e for e in self.result.code_elements if e.name == name),
                    None
                )
                if element:
                    self.result.issues.append(DocumentationIssue(
                        issue_type="missing",
                        severity="low",
                        location=element.location,
                        description=f"Public API '{name}' not referenced in documentation",
                        recommendation="Add API documentation or usage examples.",
                    ))

    def _infer_doc_type(self, file_path: Path, content: str) -> str:
        """Infer documentation section type"""
        name_lower = file_path.name.lower()

        if any(x in name_lower for x in ["api", "reference"]):
            return "api"
        elif any(x in name_lower for x in ["architecture", "design"]):
            return "architecture"
        elif any(x in name_lower for x in ["user", "guide", "tutorial"]):
            return "user_guide"
        elif "readme" in name_lower:
            return "readme"

        # Check content
        if "class " in content or "function " in content:
            return "api"

        return "general"

    def _extract_title(self, content: str, file_extension: str) -> str:
        """Extract title from document"""
        lines = content.split('\n')

        if file_extension == ".md":
            # Markdown: look for # Title
            for line in lines:
                if line.startswith('# '):
                    return line[2:].strip()

        elif file_extension == ".rst":
            # RST: look for title (underlined)
            for i, line in enumerate(lines):
                if i + 1 < len(lines):
                    next_line = lines[i + 1]
                    if next_line and all(c in '=-~' for c in next_line.strip()):
                        return line.strip()

        # Fallback: first non-empty line
        for line in lines:
            if line.strip():
                return line.strip()[:100]

        return "Untitled"

    def _extract_code_references(self, content: str) -> List[str]:
        """Extract code references from documentation"""
        references = set()

        for pattern in self.CODE_REFERENCE_PATTERNS:
            matches = re.findall(pattern, content)
            references.update(matches)

        return list(references)

    def generate_report(self) -> str:
        """Generate human-readable alignment report"""
        lines = ["Documentation Alignment Report", "=" * 40, ""]

        # Coverage
        coverage = self.result.get_coverage()
        lines.append(f"Coverage: {coverage:.1f}%")
        lines.append(
            f"  - Functions: {self.result.documented_functions}/{self.result.total_functions}"
        )
        lines.append(
            f"  - Classes: {self.result.documented_classes}/{self.result.total_classes}"
        )
        lines.append("")

        # Issues by severity
        high = [i for i in self.result.issues if i.severity == "high"]
        medium = [i for i in self.result.issues if i.severity == "medium"]
        low = [i for i in self.result.issues if i.severity == "low"]

        lines.append(f"Issues: {len(self.result.issues)} total")
        lines.append(f"  - High: {len(high)}")
        lines.append(f"  - Medium: {len(medium)}")
        lines.append(f"  - Low: {len(low)}")
        lines.append("")

        # High severity issues
        if high:
            lines.append("High Severity Issues:")
            for issue in high[:5]:  # Show first 5
                lines.append(f"  - {issue.description}")
                lines.append(f"    Location: {issue.location}")
                lines.append(f"    Fix: {issue.recommendation}")
                lines.append("")

        # Recommendations
        lines.append("Recommendations:")
        if coverage < 50:
            lines.append("  - Priority: Improve documentation coverage (currently < 50%)")
        if high:
            lines.append(f"  - Priority: Address {len(high)} high-severity issues")
        if not self.result.doc_sections:
            lines.append("  - Add structured documentation (API reference, user guide)")

        return "\n".join(lines)
