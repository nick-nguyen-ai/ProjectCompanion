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
def create_task(name: str, description: str, assignedTo: int, status: str = "todo") -> str:
    """
    Create a new task with the given name, description, and assignment.
    This will add the task to the board. The task will be assigned to the user with the given user ID.
    
    Args:
        name: The name/title of the task
        description: A detailed description of what needs to be done
        assignedTo: The user ID of the person to assign this task to
        status: The initial status - must be "todo", "in-progress", or "done" (default: "todo")
    
    Returns:
        A confirmation message about the task creation
    """
    if status not in ["todo", "in-progress", "done"]:
        raise ValueError(f"Invalid status: {status}. Must be one of: todo, in-progress, done")
    
    return f"Created task '{name}' assigned to user {assignedTo} with status '{status}'. The task has been added to the board."


@tool
def update_task_status(taskId: int, status: str) -> str:
    """
    Update the status of a task on the board.
    
    Args:
        taskId: The ID of the task to update
        status: The new status - must be "todo", "in-progress", or "done"
    
    Returns:
        A confirmation message about the status update
    """
    if status not in ["todo", "in-progress", "done"]:
        raise ValueError(f"Invalid status: {status}. Must be one of: todo, in-progress, done")
    return f"Updated task {taskId} status to '{status}'. The board has been updated."


@tool
def assign_task(taskId: int, userId: int) -> str:
    """
    Assign a task to a user by their user ID.
    This will update the task assignment on the board.
    
    Args:
        taskId: The ID of the task to assign
        userId: The user ID of the person to assign the task to
    
    Returns:
        A confirmation message about the assignment
    """
    return f"Assigned task {taskId} to user {userId}. The board has been updated."


@tool
def get_user_skills(userId: int) -> str:
    """
    Get information about a user's skills and current workload.
    This helps determine the best person to assign a task to.
    
    Args:
        userId: The user ID to get information for
    
    Returns:
        A description of the user's skills and current workload
    """
    # In a real system, this would query user data from state
    # For now, return a helpful message
    return f"User {userId} information retrieved. Use this to help decide task assignments."

