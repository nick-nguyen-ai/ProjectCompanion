"""
Utility Functions
Common helpers used across ProjectCompanion
"""

import logging
from pathlib import Path
from datetime import datetime
from typing import Optional
import yaml


def setup_logging(log_path: str = "team_logs/agent/activity.log",
                  level: str = "INFO") -> logging.Logger:
    """
    Set up logging configuration.

    Args:
        log_path: Path to log file
        level: Logging level (DEBUG/INFO/WARNING/ERROR)

    Returns:
        Configured logger instance
    """
    # Create logger
    logger = logging.getLogger("ProjectCompanion")
    logger.setLevel(getattr(logging, level.upper()))

    # Create log directory if needed
    log_file = Path(log_path)
    log_file.parent.mkdir(parents=True, exist_ok=True)

    # File handler
    fh = logging.FileHandler(log_file, encoding='utf-8')
    fh.setLevel(logging.DEBUG)

    # Console handler
    ch = logging.StreamHandler()
    ch.setLevel(logging.INFO)

    # Formatter
    formatter = logging.Formatter(
        "[%(asctime)s] [%(levelname)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    fh.setFormatter(formatter)
    ch.setFormatter(formatter)

    # Add handlers
    logger.addHandler(fh)
    logger.addHandler(ch)

    return logger


def load_config(config_path: str = ".agent_core/config.yaml") -> dict:
    """
    Load configuration from YAML file.

    Args:
        config_path: Path to config file

    Returns:
        Configuration dictionary
    """
    config_file = Path(config_path)

    if not config_file.exists():
        raise FileNotFoundError(f"Config file not found: {config_path}")

    with open(config_file, 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)

    return config


def get_timestamp() -> str:
    """
    Get current UTC timestamp in ISO format.

    Returns:
        ISO format timestamp string
    """
    return datetime.utcnow().isoformat() + "Z"


def format_date(date_str: Optional[str] = None) -> str:
    """
    Format date string for display.

    Args:
        date_str: ISO format date string (defaults to current date)

    Returns:
        Formatted date string (YYYY-MM-DD)
    """
    if date_str is None:
        return datetime.utcnow().strftime("%Y-%m-%d")

    try:
        dt = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
        return dt.strftime("%Y-%m-%d")
    except Exception:
        return date_str


def ensure_dir(path: Path) -> Path:
    """
    Ensure directory exists, create if not.

    Args:
        path: Directory path

    Returns:
        Path object
    """
    path = Path(path)
    path.mkdir(parents=True, exist_ok=True)
    return path


def read_markdown_file(file_path: Path) -> str:
    """
    Read markdown file content.

    Args:
        file_path: Path to markdown file

    Returns:
        File content as string
    """
    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    with open(file_path, 'r', encoding='utf-8') as f:
        return f.read()


def write_markdown_file(file_path: Path, content: str) -> None:
    """
    Write content to markdown file.

    Args:
        file_path: Path to markdown file
        content: Content to write
    """
    file_path = Path(file_path)
    file_path.parent.mkdir(parents=True, exist_ok=True)

    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)


def get_risk_tier_requirements(risk_tier: str) -> dict:
    """
    Get validation requirements based on risk tier.

    Args:
        risk_tier: Risk tier (Low/Medium/High)

    Returns:
        Dictionary of requirements
    """
    requirements = {
        "High": {
            "min_test_queries": 1000,
            "adversarial_testing": True,
            "performance_benchmarks": True,
            "documentation": "comprehensive",
            "approval_level": "VP",
            "test_categories": ["retrieval_quality", "groundedness", "safety",
                              "performance", "edge_cases", "adversarial"]
        },
        "Medium": {
            "min_test_queries": 500,
            "adversarial_testing": False,
            "performance_benchmarks": True,
            "documentation": "standard",
            "approval_level": "Director",
            "test_categories": ["retrieval_quality", "groundedness", "safety",
                              "performance"]
        },
        "Low": {
            "min_test_queries": 100,
            "adversarial_testing": False,
            "performance_benchmarks": False,
            "documentation": "minimal",
            "approval_level": "Manager",
            "test_categories": ["smoke_test", "safety"]
        }
    }

    return requirements.get(risk_tier, requirements["Medium"])


def get_system_type_tests(system_type: str) -> list:
    """
    Get recommended tests based on system type.

    Args:
        system_type: System type (Chatbot/RAG/Agentic/Guardrail)

    Returns:
        List of recommended test types
    """
    tests = {
        "Chatbot": [
            "intent_classification",
            "response_quality",
            "context_handling",
            "safety_guardrails",
            "latency"
        ],
        "RAG": [
            "retrieval_precision",
            "retrieval_recall",
            "groundedness",
            "answer_quality",
            "hallucination_detection",
            "latency"
        ],
        "Agentic": [
            "tool_usage_correctness",
            "multi_step_reasoning",
            "failure_recovery",
            "safety_constraints",
            "tool_call_validation"
        ],
        "Guardrail": [
            "pii_detection",
            "harmful_content_filtering",
            "jailbreak_resistance",
            "policy_compliance",
            "false_positive_rate"
        ]
    }

    return tests.get(system_type, [])


if __name__ == "__main__":
    # Test utilities
    print("Testing utils...")

    # Test logging
    logger = setup_logging()
    logger.info("Test log message")
    print("✅ Logging setup successful")

    # Test timestamp
    ts = get_timestamp()
    print(f"✅ Timestamp: {ts}")

    # Test risk tier requirements
    reqs = get_risk_tier_requirements("High")
    print(f"✅ High risk tier requires {reqs['min_test_queries']} test queries")

    # Test system type tests
    tests = get_system_type_tests("RAG")
    print(f"✅ RAG systems require {len(tests)} test categories")

    print("✅ All tests passed!")
