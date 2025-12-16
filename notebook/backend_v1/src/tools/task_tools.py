from typing import List, Dict, Any
from langchain_core.tools import tool
from pydantic import BaseModel, Field


class CreateTaskInput(BaseModel):
    name: str = Field(description="Task name")
    description: str = Field(description="Task description")
    assignedTo: str = Field(description="Team member name to assign task to (e.g., 'Louis', 'Nick', 'Emily')")
    status: str = Field(default="pending", description="Task status: pending, in_progress, or completed")
    category: str = Field(default="Planning", description="Task category (e.g., 'Planning', 'Testing', 'Development')")
    priority: str = Field(default="Medium", description="Task priority: High, Medium, or Low")


class UpdateTaskStatusInput(BaseModel):
    taskId: str = Field(description="Task ID to update (e.g., 'T001', 'T002')")
    status: str = Field(description="New status: pending, in_progress, or completed")


class AssignTaskInput(BaseModel):
    taskId: str = Field(description="Task ID to assign (e.g., 'T001', 'T002')")
    assignedTo: str = Field(description="Team member name to assign task to (e.g., 'Louis', 'Nick', 'Emily')")


@tool
def create_task(name: str, description: str, assignedTo: str, status: str = "pending", category: str = "Planning", priority: str = "Medium") -> Dict[str, Any]:
    """Create a new task with the given name, description, and assignment."""
    return {
        "Task_ID": "",  # Will be set by state management
        "Task_Name": name,
        "Description": description,
        "Owner": assignedTo,
        "Status": status,
        "Category": category,
        "Priority": priority,
    }


@tool
def update_task_status(taskId: str, status: str) -> Dict[str, Any]:
    """Update the status of a task. Status must be: pending, in_progress, or completed."""
    if status not in ["pending", "in_progress", "completed"]:
        raise ValueError(f"Invalid status: {status}. Must be one of: pending, in_progress, completed")
    return {
        "Task_ID": taskId,
        "Status": status,
    }


@tool
def assign_task(taskId: str, assignedTo: str) -> Dict[str, Any]:
    """Assign a task to a team member by their name."""
    return {
        "Task_ID": taskId,
        "Owner": assignedTo,
    }


@tool
def get_user_skills(userName: str) -> Dict[str, Any]:
    """Get user skills and capabilities by user name."""
    # This would typically query user data from state
    # For now, return a placeholder
    return {
        "name": userName,
        "skills": [],
        "currentLoad": 0,
    }

