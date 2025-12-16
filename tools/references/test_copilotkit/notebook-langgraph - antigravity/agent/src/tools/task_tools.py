from typing import List, Dict, Any
from langchain_core.tools import tool
from pydantic import BaseModel, Field


class CreateTaskInput(BaseModel):
    name: str = Field(description="Task name")
    description: str = Field(description="Task description")
    assignedTo: int = Field(description="User ID to assign task to")
    status: str = Field(default="todo", description="Task status: todo, in-progress, or done")


class UpdateTaskStatusInput(BaseModel):
    taskId: int = Field(description="Task ID to update")
    status: str = Field(description="New status: todo, in-progress, or done")


class AssignTaskInput(BaseModel):
    taskId: int = Field(description="Task ID to assign")
    userId: int = Field(description="User ID to assign task to")


@tool
def create_task(name: str, description: str, assignedTo: int, status: str = "todo") -> Dict[str, Any]:
    """Create a new task with the given name, description, and assignment."""
    return {
        "id": 0,  # Will be set by state management
        "name": name,
        "description": description,
        "status": status,
        "assignedTo": assignedTo,
    }


@tool
def update_task_status(taskId: int, status: str) -> Dict[str, Any]:
    """Update the status of a task. Status must be: todo, in-progress, or done."""
    if status not in ["todo", "in-progress", "done"]:
        raise ValueError(f"Invalid status: {status}. Must be one of: todo, in-progress, done")
    return {
        "taskId": taskId,
        "status": status,
    }


@tool
def assign_task(taskId: int, userId: int) -> Dict[str, Any]:
    """Assign a task to a user by their user ID."""
    return {
        "taskId": taskId,
        "userId": userId,
    }


@tool
def get_user_skills(userId: int) -> Dict[str, Any]:
    """Get user skills and capabilities by user ID."""
    # This would typically query a database or user profile system
    # For now, return a placeholder
    return {
        "userId": userId,
        "skills": [],
        "currentLoad": 0,
    }

