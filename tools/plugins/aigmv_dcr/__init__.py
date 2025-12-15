"""
AIGMV Deep Code Reviewer (DCR) Plugin

A comprehensive code analysis plugin for GenAI validation projects.
Performs AST-based analysis, framework detection, workflow extraction,
and documentation alignment checking.

Version: 1.0.0
"""

__version__ = "1.0.0"

from .analyzer import CodeAnalyzer
from .framework_detector import FrameworkDetector
from .workflow_extractor import WorkflowExtractor
from .doc_aligner import DocAligner

__all__ = [
    "CodeAnalyzer",
    "FrameworkDetector",
    "WorkflowExtractor",
    "DocAligner",
]
