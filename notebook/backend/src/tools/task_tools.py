"""
Task management tools for the Notebook Agent
These tools update the agent state when called
"""
from typing import Dict, Any, List
from langchain_core.tools import tool
import re


@tool
def create_task(
    name: str,
    description: str,
    assignedTo: str,
    category: str = "Planning",
    priority: str = "Medium",
    status: str = "pending"
) -> str:
    """
    Create a new task with the given name, description, and assignment.
    The task will be assigned to the team member by name (Louis, Nick, or Emily).
    This will add the task to the board.
    
    Args:
        name: The name/title of the task
        description: A detailed description of what needs to be done
        assignedTo: The name of the team member to assign this task to (must be "Louis", "Nick", or "Emily")
        category: The task category - must be one of: Planning, Management, Analysis, Testing, Reporting, Communication (default: "Planning")
        priority: The task priority - must be "Low", "Medium", or "High" (default: "Medium")
        status: The initial status - must be "pending", "in_progress", or "completed" (default: "pending")
    
    Returns:
        A confirmation message about the task creation
    """
    valid_statuses = ["pending", "in_progress", "completed"]
    if status not in valid_statuses:
        raise ValueError(f"Invalid status: {status}. Must be one of: {valid_statuses}")
    
    valid_priorities = ["Low", "Medium", "High"]
    if priority not in valid_priorities:
        raise ValueError(f"Invalid priority: {priority}. Must be one of: {valid_priorities}")
    
    valid_categories = ["Planning", "Management", "Analysis", "Testing", "Reporting", "Communication"]
    if category not in valid_categories:
        raise ValueError(f"Invalid category: {category}. Must be one of: {valid_categories}")
    
    valid_owners = ["Louis", "Nick", "Emily"]
    if assignedTo not in valid_owners:
        raise ValueError(f"Invalid owner: {assignedTo}. Must be one of: {valid_owners}")
    
    return f"Created task '{name}' assigned to {assignedTo} with status '{status}'. The task has been added to the board."


@tool
def update_task_status(taskId: str, status: str) -> str:
    """
    Update the status of a task on the board.
    
    Args:
        taskId: The ID of the task to update (e.g., "T001", "T010")
        status: The new status - must be "pending", "in_progress", or "completed"
    
    Returns:
        A confirmation message about the status update
    """
    valid_statuses = ["pending", "in_progress", "completed"]
    if status not in valid_statuses:
        raise ValueError(f"Invalid status: {status}. Must be one of: {valid_statuses}")
    
    return f"Updated task {taskId} status to '{status}'. The board has been updated."


@tool
def assign_task(taskId: str, ownerName: str) -> str:
    """
    Assign a task to a team member by their name.
    This will update the task assignment on the board.
    
    Args:
        taskId: The ID of the task to assign (e.g., "T001", "T010")
        ownerName: The name of the team member to assign the task to (must be "Louis", "Nick", or "Emily")
    
    Returns:
        A confirmation message about the assignment
    """
    valid_owners = ["Louis", "Nick", "Emily"]
    if ownerName not in valid_owners:
        raise ValueError(f"Invalid owner: {ownerName}. Must be one of: {valid_owners}")
    
    return f"Assigned task {taskId} to {ownerName}. The board has been updated."


@tool
def get_user_skills(ownerName: str) -> Dict[str, Any]:
    """
    Get information about a team member's skills and current workload.
    This helps determine the best person to assign a task to.
    
    Args:
        ownerName: The name of the team member (must be "Louis", "Nick", or "Emily")
    
    Returns:
        A dictionary with the user's skills, role, and current workload information
    """
    valid_owners = ["Louis", "Nick", "Emily"]
    if ownerName not in valid_owners:
        raise ValueError(f"Invalid owner: {ownerName}. Must be one of: {valid_owners}")
    
    # This will be populated from state in the tool node
    return {
        "name": ownerName,
        "message": f"Retrieved information for {ownerName}. Use this to help decide task assignments."
    }


@tool
def analyze_conversation(conversation: str) -> Dict[str, Any]:
    """
    Analyze a conversation to extract task assignments, users, and their roles.
    Returns structured data about tasks and assignments.
    
    Args:
        conversation: The conversation text to analyze
    
    Returns:
        A dictionary with extracted tasks, assignments, and user mentions
    """
    tasks = []
    assignments = {}
    
    # Pattern to find task mentions (numbered lists, bullet points, etc.)
    task_pattern = r'(\d+)\.\s*([^-\n]+?)(?:-|needs|requires|should)'
    task_matches = re.findall(task_pattern, conversation, re.IGNORECASE)
    
    # Pattern to find user assignments (names followed by action verbs)
    assignment_pattern = r'(Louis|Nick|Emily):\s*I\s+(?:can|will|am|have|take|handle)'
    user_matches = re.findall(assignment_pattern, conversation, re.IGNORECASE)
    
    # Extract task names and requirements
    for match in task_matches:
        task_num = match[0]
        task_desc = match[1].strip()
        tasks.append({
            "number": task_num,
            "description": task_desc,
        })
    
    # Extract user names and their assignments
    lines = conversation.split('\n')
    for line in lines:
        for user in ["Louis", "Nick", "Emily"]:
            if user in line and ('take' in line.lower() or 'handle' in line.lower() or 'do' in line.lower()):
                # Find what task they're taking
                for task in tasks:
                    if task['description'].lower() in line.lower():
                        assignments[user] = task['description']
                        break
    
    return {
        "tasks": tasks,
        "assignments": assignments,
        "users": list(set(user_matches)),
    }


@tool
def suggest_allocation(
    taskDescription: str,
    ownerName: str
) -> Dict[str, Any]:
    """
    Suggest task allocation based on task description and team member.
    This helps determine if a task is a good fit for a team member.
    
    Args:
        taskDescription: Description of the task
        ownerName: Name of the team member to check (must be "Louis", "Nick", or "Emily")
    
    Returns:
        A dictionary with allocation recommendation and reasoning
    """
    valid_owners = ["Louis", "Nick", "Emily"]
    if ownerName not in valid_owners:
        raise ValueError(f"Invalid owner: {ownerName}. Must be one of: {valid_owners}")
    
    # Simple scoring logic (will be enhanced with actual user data from state)
    task_lower = taskDescription.lower()
    
    # Basic skill matching
    score = 50  # Base score
    
    # Role-based matching
    if ownerName == "Louis" and any(word in task_lower for word in ["plan", "manage", "report", "coordinate", "stakeholder"]):
        score += 30
    elif ownerName == "Nick" and any(word in task_lower for word in ["test", "evaluate", "validate", "safety", "llm", "rag"]):
        score += 30
    elif ownerName == "Emily" and any(word in task_lower for word in ["code", "review", "performance", "technical", "architecture"]):
        score += 30
    
    return {
        "taskDescription": taskDescription,
        "ownerName": ownerName,
        "recommended": score > 50,
        "score": score,
        "reason": f"Score: {score} based on role and task description match",
    }

