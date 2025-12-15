"""
Framework Detector - Identify GenAI frameworks and libraries in codebases

Detects and analyzes usage of:
- LangChain / LangGraph / LangSmith
- LlamaIndex
- Semantic Kernel
- Haystack
- Direct API usage (OpenAI, Anthropic, HuggingFace, Cohere, etc.)
- Custom implementations
"""

import re
import logging
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple
from dataclasses import dataclass, field
from collections import defaultdict

logger = logging.getLogger(__name__)


@dataclass
class FrameworkUsage:
    """Information about a detected framework"""
    name: str
    version: Optional[str] = None
    confidence: float = 0.0  # 0.0 to 1.0
    evidence: List[str] = field(default_factory=list)  # File paths where detected
    components_used: Set[str] = field(default_factory=set)  # Specific components imported
    usage_count: int = 0  # Number of times framework is used


@dataclass
class DetectionResult:
    """Complete framework detection result"""
    frameworks: Dict[str, FrameworkUsage] = field(default_factory=dict)
    api_providers: Dict[str, FrameworkUsage] = field(default_factory=dict)
    custom_implementations: List[str] = field(default_factory=list)

    def get_primary_framework(self) -> Optional[str]:
        """Get the most-used framework"""
        if not self.frameworks:
            return None
        return max(self.frameworks.items(), key=lambda x: x[1].usage_count)[0]

    def to_dict(self) -> Dict:
        """Convert to dictionary for JSON serialization"""
        return {
            "frameworks": {
                name: {
                    "version": usage.version,
                    "confidence": usage.confidence,
                    "evidence": usage.evidence,
                    "components_used": list(usage.components_used),
                    "usage_count": usage.usage_count,
                }
                for name, usage in self.frameworks.items()
            },
            "api_providers": {
                name: {
                    "confidence": usage.confidence,
                    "evidence": usage.evidence,
                    "usage_count": usage.usage_count,
                }
                for name, usage in self.api_providers.items()
            },
            "custom_implementations": self.custom_implementations,
            "primary_framework": self.get_primary_framework(),
        }


class FrameworkDetector:
    """
    Detect GenAI frameworks and libraries in a codebase

    Usage:
        detector = FrameworkDetector()
        result = detector.detect(Path("/path/to/code"))

        print(f"Primary framework: {result.get_primary_framework()}")
        for framework, usage in result.frameworks.items():
            print(f"{framework}: {usage.usage_count} usages")
    """

    # Framework detection patterns
    FRAMEWORK_PATTERNS = {
        "langchain": {
            "imports": [
                r"from langchain",
                r"import langchain",
                r"from langchain_",
            ],
            "components": {
                "chains": ["LLMChain", "ConversationChain", "SequentialChain"],
                "prompts": ["PromptTemplate", "ChatPromptTemplate"],
                "memory": ["ConversationBufferMemory", "ConversationSummaryMemory"],
                "vectorstores": ["Chroma", "FAISS", "Pinecone"],
                "retrievers": ["VectorStoreRetriever"],
                "agents": ["AgentExecutor", "create_react_agent"],
            },
            "confidence_boost": 1.0,
        },
        "langgraph": {
            "imports": [
                r"from langgraph",
                r"import langgraph",
            ],
            "components": {
                "graph": ["StateGraph", "MessageGraph"],
                "nodes": ["add_node", "add_edge"],
            },
            "confidence_boost": 1.0,
        },
        "llamaindex": {
            "imports": [
                r"from llama_index",
                r"import llama_index",
            ],
            "components": {
                "indices": ["VectorStoreIndex", "GPTVectorStoreIndex"],
                "query": ["QueryEngine"],
                "storage": ["StorageContext"],
            },
            "confidence_boost": 1.0,
        },
        "semantic_kernel": {
            "imports": [
                r"import semantic_kernel",
                r"from semantic_kernel",
            ],
            "components": {
                "kernel": ["Kernel"],
                "functions": ["SKFunction"],
                "planners": ["SequentialPlanner"],
            },
            "confidence_boost": 1.0,
        },
        "haystack": {
            "imports": [
                r"from haystack",
                r"import haystack",
            ],
            "components": {
                "pipelines": ["Pipeline"],
                "nodes": ["PromptNode", "Retriever"],
            },
            "confidence_boost": 1.0,
        },
    }

    # API provider patterns
    API_PATTERNS = {
        "openai": {
            "imports": [r"import openai", r"from openai"],
            "code_patterns": [
                r"openai\.chat\.completions",
                r"openai\.completions",
                r"OpenAI\(",
            ],
            "env_vars": ["OPENAI_API_KEY"],
        },
        "anthropic": {
            "imports": [r"import anthropic", r"from anthropic"],
            "code_patterns": [
                r"anthropic\.messages",
                r"Anthropic\(",
                r"claude-",
            ],
            "env_vars": ["ANTHROPIC_API_KEY"],
        },
        "cohere": {
            "imports": [r"import cohere", r"from cohere"],
            "code_patterns": [r"cohere\.Client"],
            "env_vars": ["COHERE_API_KEY"],
        },
        "huggingface": {
            "imports": [
                r"from transformers",
                r"import transformers",
                r"from huggingface_hub",
            ],
            "code_patterns": [
                r"pipeline\(",
                r"AutoModel",
                r"AutoTokenizer",
            ],
            "env_vars": ["HUGGINGFACE_API_KEY", "HF_TOKEN"],
        },
    }

    # Custom implementation indicators
    CUSTOM_INDICATORS = [
        "custom_llm",
        "custom_agent",
        "proprietary",
        "internal",
    ]

    def __init__(self):
        self.result = DetectionResult()

    def detect(self, root_path: Path) -> DetectionResult:
        """
        Detect frameworks in a codebase

        Args:
            root_path: Root directory to analyze

        Returns:
            DetectionResult with all detected frameworks
        """
        logger.info(f"Detecting frameworks in: {root_path}")

        # Reset result
        self.result = DetectionResult()

        # Check requirements files
        self._check_requirements(root_path)

        # Analyze Python files
        python_files = list(root_path.rglob("*.py"))
        for file_path in python_files:
            try:
                self._analyze_file(file_path)
            except Exception as e:
                logger.error(f"Failed to analyze {file_path}: {e}")

        # Calculate confidence scores
        self._calculate_confidence()

        logger.info(f"Detection complete: {len(self.result.frameworks)} frameworks found")
        return self.result

    def _check_requirements(self, root_path: Path) -> None:
        """Check requirements.txt and pyproject.toml for dependencies"""
        # Check requirements.txt
        req_file = root_path / "requirements.txt"
        if req_file.exists():
            self._parse_requirements_txt(req_file)

        # Check pyproject.toml
        pyproject_file = root_path / "pyproject.toml"
        if pyproject_file.exists():
            self._parse_pyproject_toml(pyproject_file)

        # Check setup.py
        setup_file = root_path / "setup.py"
        if setup_file.exists():
            self._parse_setup_py(setup_file)

    def _parse_requirements_txt(self, file_path: Path) -> None:
        """Parse requirements.txt for framework dependencies"""
        try:
            with open(file_path, 'r') as f:
                content = f.read()

            for framework_name, patterns in self.FRAMEWORK_PATTERNS.items():
                if framework_name in content.lower():
                    # Try to extract version
                    version_match = re.search(
                        rf"{framework_name}[=<>]=*([0-9.]+)",
                        content,
                        re.IGNORECASE
                    )
                    version = version_match.group(1) if version_match else None

                    if framework_name not in self.result.frameworks:
                        self.result.frameworks[framework_name] = FrameworkUsage(
                            name=framework_name,
                            version=version,
                            evidence=[str(file_path)],
                        )
                    else:
                        self.result.frameworks[framework_name].version = version
                        self.result.frameworks[framework_name].evidence.append(str(file_path))

            # Check for API providers
            for provider_name in self.API_PATTERNS.keys():
                if provider_name in content.lower():
                    version_match = re.search(
                        rf"{provider_name}[=<>]=*([0-9.]+)",
                        content,
                        re.IGNORECASE
                    )
                    version = version_match.group(1) if version_match else None

                    if provider_name not in self.result.api_providers:
                        self.result.api_providers[provider_name] = FrameworkUsage(
                            name=provider_name,
                            version=version,
                            evidence=[str(file_path)],
                        )

        except Exception as e:
            logger.error(f"Failed to parse {file_path}: {e}")

    def _parse_pyproject_toml(self, file_path: Path) -> None:
        """Parse pyproject.toml for framework dependencies"""
        try:
            with open(file_path, 'r') as f:
                content = f.read()

            # Similar to requirements.txt parsing
            for framework_name in self.FRAMEWORK_PATTERNS.keys():
                if framework_name in content.lower():
                    if framework_name not in self.result.frameworks:
                        self.result.frameworks[framework_name] = FrameworkUsage(
                            name=framework_name,
                            evidence=[str(file_path)],
                        )
                    else:
                        self.result.frameworks[framework_name].evidence.append(str(file_path))

        except Exception as e:
            logger.error(f"Failed to parse {file_path}: {e}")

    def _parse_setup_py(self, file_path: Path) -> None:
        """Parse setup.py for framework dependencies"""
        try:
            with open(file_path, 'r') as f:
                content = f.read()

            for framework_name in self.FRAMEWORK_PATTERNS.keys():
                if framework_name in content.lower():
                    if framework_name not in self.result.frameworks:
                        self.result.frameworks[framework_name] = FrameworkUsage(
                            name=framework_name,
                            evidence=[str(file_path)],
                        )

        except Exception as e:
            logger.error(f"Failed to parse {file_path}: {e}")

    def _analyze_file(self, file_path: Path) -> None:
        """Analyze a single Python file for framework usage"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            # Check for framework imports and usage
            self._detect_frameworks_in_code(content, file_path)

            # Check for API provider usage
            self._detect_api_providers_in_code(content, file_path)

            # Check for custom implementations
            self._detect_custom_implementations(content, file_path)

        except Exception as e:
            logger.error(f"Failed to read {file_path}: {e}")

    def _detect_frameworks_in_code(self, content: str, file_path: Path) -> None:
        """Detect framework usage in code"""
        for framework_name, config in self.FRAMEWORK_PATTERNS.items():
            # Check imports
            import_found = False
            for import_pattern in config["imports"]:
                if re.search(import_pattern, content):
                    import_found = True
                    break

            if import_found:
                # Initialize or update framework usage
                if framework_name not in self.result.frameworks:
                    self.result.frameworks[framework_name] = FrameworkUsage(
                        name=framework_name,
                        evidence=[str(file_path)],
                    )
                else:
                    if str(file_path) not in self.result.frameworks[framework_name].evidence:
                        self.result.frameworks[framework_name].evidence.append(str(file_path))

                # Check for specific components
                for category, components in config.get("components", {}).items():
                    for component in components:
                        if component in content:
                            self.result.frameworks[framework_name].components_used.add(component)
                            self.result.frameworks[framework_name].usage_count += content.count(component)

    def _detect_api_providers_in_code(self, content: str, file_path: Path) -> None:
        """Detect API provider usage in code"""
        for provider_name, config in self.API_PATTERNS.items():
            found = False

            # Check imports
            for import_pattern in config["imports"]:
                if re.search(import_pattern, content):
                    found = True
                    break

            # Check code patterns
            if not found:
                for code_pattern in config.get("code_patterns", []):
                    if re.search(code_pattern, content):
                        found = True
                        break

            if found:
                if provider_name not in self.result.api_providers:
                    self.result.api_providers[provider_name] = FrameworkUsage(
                        name=provider_name,
                        evidence=[str(file_path)],
                        usage_count=1,
                    )
                else:
                    if str(file_path) not in self.result.api_providers[provider_name].evidence:
                        self.result.api_providers[provider_name].evidence.append(str(file_path))
                    self.result.api_providers[provider_name].usage_count += 1

    def _detect_custom_implementations(self, content: str, file_path: Path) -> None:
        """Detect custom/proprietary implementations"""
        for indicator in self.CUSTOM_INDICATORS:
            if indicator.lower() in content.lower():
                if str(file_path) not in self.result.custom_implementations:
                    self.result.custom_implementations.append(str(file_path))

    def _calculate_confidence(self) -> None:
        """Calculate confidence scores for detected frameworks"""
        for framework_name, usage in self.result.frameworks.items():
            confidence = 0.0

            # Base confidence from evidence count
            confidence += min(len(usage.evidence) * 0.1, 0.5)

            # Confidence from components used
            confidence += min(len(usage.components_used) * 0.05, 0.3)

            # Confidence from usage count
            confidence += min(usage.usage_count * 0.01, 0.2)

            # Cap at 1.0
            usage.confidence = min(confidence, 1.0)

        # Calculate confidence for API providers
        for provider_name, usage in self.result.api_providers.items():
            confidence = 0.0
            confidence += min(len(usage.evidence) * 0.2, 0.6)
            confidence += min(usage.usage_count * 0.05, 0.4)
            usage.confidence = min(confidence, 1.0)

    def get_summary(self) -> str:
        """Get a human-readable summary of detected frameworks"""
        lines = ["Framework Detection Summary", "=" * 40]

        if self.result.frameworks:
            lines.append("\nFrameworks:")
            for name, usage in sorted(
                self.result.frameworks.items(),
                key=lambda x: x[1].confidence,
                reverse=True
            ):
                version_str = f" (v{usage.version})" if usage.version else ""
                lines.append(
                    f"  - {name}{version_str}: "
                    f"{usage.usage_count} usages, "
                    f"{len(usage.components_used)} components, "
                    f"confidence={usage.confidence:.2f}"
                )

        if self.result.api_providers:
            lines.append("\nAPI Providers:")
            for name, usage in sorted(
                self.result.api_providers.items(),
                key=lambda x: x[1].confidence,
                reverse=True
            ):
                lines.append(
                    f"  - {name}: "
                    f"{usage.usage_count} usages, "
                    f"confidence={usage.confidence:.2f}"
                )

        if self.result.custom_implementations:
            lines.append(f"\nCustom Implementations: {len(self.result.custom_implementations)} files")

        primary = self.result.get_primary_framework()
        if primary:
            lines.append(f"\nPrimary Framework: {primary}")

        return "\n".join(lines)
