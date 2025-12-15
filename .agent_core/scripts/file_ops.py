"""
File Operations Module
Provides atomic JSON operations for context_ledger.json with schema validation.
"""

import json
import os
import tempfile
from pathlib import Path
from typing import Dict, Any, Callable, Optional
from datetime import datetime
import threading

# Thread lock for atomic operations
_ledger_lock = threading.Lock()

# Schema definition for context ledger
LEDGER_SCHEMA = {
    "project_metadata": {
        "name": str,
        "risk_tier": str,
        "system_type": str,
        "template_version": str,
        "created_at": str,
        "updated_at": str
    },
    "team_members": list,
    "validation_plan": dict,
    "system_map": dict,
    "findings": list,
    "reports": dict
}


class ValidationError(Exception):
    """Raised when schema validation fails"""
    pass


def get_ledger_path() -> Path:
    """Get the path to context_ledger.json"""
    # Assume we're running from project root
    return Path(".agent_core/context_ledger.json")


def validate_ledger_schema(ledger: Dict[str, Any]) -> bool:
    """
    Validate that ledger conforms to expected schema.

    Args:
        ledger: Dictionary to validate

    Returns:
        True if valid

    Raises:
        ValidationError: If schema is invalid
    """
    required_keys = ["project_metadata", "team_members", "validation_plan",
                     "system_map", "findings", "reports"]

    for key in required_keys:
        if key not in ledger:
            raise ValidationError(f"Missing required key: {key}")

    # Validate project_metadata structure
    if "project_metadata" in ledger:
        meta = ledger["project_metadata"]
        required_meta_keys = ["name", "risk_tier", "system_type", "template_version",
                              "created_at", "updated_at"]
        for key in required_meta_keys:
            if key not in meta:
                raise ValidationError(f"Missing required metadata key: {key}")

    # Validate types
    if not isinstance(ledger["team_members"], list):
        raise ValidationError("team_members must be a list")
    if not isinstance(ledger["validation_plan"], dict):
        raise ValidationError("validation_plan must be a dict")
    if not isinstance(ledger["system_map"], dict):
        raise ValidationError("system_map must be a dict")
    if not isinstance(ledger["findings"], list):
        raise ValidationError("findings must be a list")
    if not isinstance(ledger["reports"], dict):
        raise ValidationError("reports must be a dict")

    return True


def atomic_write_json(file_path: Path, data: Dict[str, Any]) -> None:
    """
    Write JSON file atomically using temp file + rename pattern.

    This prevents corruption from concurrent writes or crashes mid-write.

    Args:
        file_path: Target file path
        data: Dictionary to write as JSON

    Raises:
        IOError: If write fails
    """
    file_path = Path(file_path)

    # Ensure parent directory exists
    file_path.parent.mkdir(parents=True, exist_ok=True)

    # Create temp file in same directory (ensures atomic rename on same filesystem)
    temp_path = file_path.with_suffix('.tmp')

    try:
        # Write to temp file
        with open(temp_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        # Atomic rename (on most filesystems)
        # On Windows, need to remove target first if it exists
        if os.name == 'nt' and file_path.exists():
            os.replace(temp_path, file_path)
        else:
            os.rename(temp_path, file_path)

    except Exception as e:
        # Clean up temp file on error
        if temp_path.exists():
            temp_path.unlink()
        raise IOError(f"Failed to write {file_path}: {e}")


def read_context_ledger(ledger_path: Optional[Path] = None) -> Dict[str, Any]:
    """
    Read context ledger with schema validation.

    Args:
        ledger_path: Optional path to ledger file (defaults to standard location)

    Returns:
        Ledger dictionary

    Raises:
        FileNotFoundError: If ledger doesn't exist
        ValidationError: If ledger schema is invalid
    """
    if ledger_path is None:
        ledger_path = get_ledger_path()

    if not ledger_path.exists():
        raise FileNotFoundError(f"Context ledger not found: {ledger_path}")

    with open(ledger_path, 'r', encoding='utf-8') as f:
        ledger = json.load(f)

    # Validate schema
    validate_ledger_schema(ledger)

    return ledger


def update_context_ledger(update_func: Callable[[Dict], Dict],
                          ledger_path: Optional[Path] = None) -> Dict[str, Any]:
    """
    Update context ledger atomically using a function.

    Thread-safe: Uses lock to prevent concurrent modifications.

    Args:
        update_func: Function that takes ledger dict and returns modified ledger dict
        ledger_path: Optional path to ledger file

    Returns:
        Updated ledger dictionary

    Raises:
        ValidationError: If updated ledger is invalid
    """
    if ledger_path is None:
        ledger_path = get_ledger_path()

    with _ledger_lock:
        # Read current ledger
        if ledger_path.exists():
            ledger = read_context_ledger(ledger_path)
        else:
            # Initialize new ledger
            ledger = create_empty_ledger()

        # Apply update function
        updated_ledger = update_func(ledger)

        # Update timestamp
        updated_ledger["project_metadata"]["updated_at"] = datetime.utcnow().isoformat() + "Z"

        # Validate updated ledger
        validate_ledger_schema(updated_ledger)

        # Write atomically
        atomic_write_json(ledger_path, updated_ledger)

        return updated_ledger


def create_empty_ledger() -> Dict[str, Any]:
    """
    Create an empty context ledger with proper schema.

    Returns:
        Empty ledger dictionary
    """
    timestamp = datetime.utcnow().isoformat() + "Z"

    return {
        "project_metadata": {
            "name": "",
            "risk_tier": "",
            "system_type": "",
            "template_version": "2.0",
            "created_at": timestamp,
            "updated_at": timestamp
        },
        "team_members": [],
        "validation_plan": {
            "phases": [],
            "tests": []
        },
        "system_map": {},
        "findings": [],
        "reports": {
            "mvr_status": "",
            "slides_status": ""
        }
    }


def initialize_context_ledger(project_name: str,
                               risk_tier: str,
                               system_type: str,
                               team_members: list = None,
                               ledger_path: Optional[Path] = None) -> Dict[str, Any]:
    """
    Initialize a new context ledger with project metadata.

    Args:
        project_name: Name of the validation project
        risk_tier: Risk tier (Low/Medium/High)
        system_type: System type (Chatbot/RAG/Agentic/Guardrail)
        team_members: Optional list of team members
        ledger_path: Optional path to ledger file

    Returns:
        Initialized ledger dictionary
    """
    if ledger_path is None:
        ledger_path = get_ledger_path()

    ledger = create_empty_ledger()
    ledger["project_metadata"]["name"] = project_name
    ledger["project_metadata"]["risk_tier"] = risk_tier
    ledger["project_metadata"]["system_type"] = system_type

    if team_members:
        ledger["team_members"] = team_members

    # Write ledger
    atomic_write_json(ledger_path, ledger)

    return ledger


def backup_ledger(ledger_path: Optional[Path] = None,
                  backup_dir: Optional[Path] = None) -> Path:
    """
    Create a backup of the context ledger.

    Args:
        ledger_path: Optional path to ledger file
        backup_dir: Optional backup directory

    Returns:
        Path to backup file
    """
    if ledger_path is None:
        ledger_path = get_ledger_path()

    if backup_dir is None:
        backup_dir = Path(".agent_core/backups")

    backup_dir.mkdir(parents=True, exist_ok=True)

    # Create backup filename with timestamp
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    backup_path = backup_dir / f"context_ledger_{timestamp}.json"

    # Copy ledger to backup
    if ledger_path.exists():
        ledger = read_context_ledger(ledger_path)
        atomic_write_json(backup_path, ledger)

    return backup_path


# Convenience functions for common operations

def get_project_metadata(ledger_path: Optional[Path] = None) -> Dict[str, Any]:
    """Get project metadata from ledger"""
    ledger = read_context_ledger(ledger_path)
    return ledger["project_metadata"]


def add_team_member(member: Dict[str, Any], ledger_path: Optional[Path] = None) -> Dict[str, Any]:
    """Add a team member to the ledger"""
    def update(ledger):
        ledger["team_members"].append(member)
        return ledger

    return update_context_ledger(update, ledger_path)


def add_finding(finding: Dict[str, Any], ledger_path: Optional[Path] = None) -> Dict[str, Any]:
    """Add a finding to the ledger"""
    def update(ledger):
        ledger["findings"].append(finding)
        return ledger

    return update_context_ledger(update, ledger_path)


def update_report_status(report_type: str, status: str, ledger_path: Optional[Path] = None) -> Dict[str, Any]:
    """Update report status in ledger"""
    def update(ledger):
        ledger["reports"][f"{report_type}_status"] = status
        return ledger

    return update_context_ledger(update, ledger_path)


if __name__ == "__main__":
    # Test atomic operations
    print("Testing file_ops...")

    # Create test ledger
    test_path = Path("test_ledger.json")

    try:
        # Initialize
        ledger = initialize_context_ledger(
            project_name="Test Project",
            risk_tier="High",
            system_type="RAG",
            ledger_path=test_path
        )
        print(f"✅ Created ledger: {ledger['project_metadata']['name']}")

        # Update
        def add_test_member(l):
            l["team_members"].append({"name": "Alice", "role": "manager"})
            return l

        ledger = update_context_ledger(add_test_member, test_path)
        print(f"✅ Updated ledger: {len(ledger['team_members'])} team members")

        # Validate
        validate_ledger_schema(ledger)
        print("✅ Schema validation passed")

        # Cleanup
        test_path.unlink()
        print("✅ All tests passed!")

    except Exception as e:
        print(f"❌ Test failed: {e}")
        if test_path.exists():
            test_path.unlink()
