from typing import List, Dict, Any
from langchain_core.tools import tool
from pydantic import BaseModel, Field
import re


class AnalyzeConversationInput(BaseModel):
    conversation: str = Field(description="The conversation text to analyze")


@tool
def analyze_conversation(conversation: str) -> Dict[str, Any]:
    """
    Analyze a conversation to extract task assignments, users, and their roles.
    Returns structured data about tasks and assignments.
    """
    # Extract tasks and assignments from conversation
    tasks = []
    assignments = {}
    
    # Pattern to find task mentions
    task_pattern = r'(\d+)\.\s*([^-\n]+?)(?:-|needs|requires)'
    task_matches = re.findall(task_pattern, conversation, re.IGNORECASE)
    
    # Pattern to find user assignments (support single names like "Louis", "Nick", "Emily")
    assignment_pattern = r'(Louis|Nick|Emily|Sarah|John|Mary):\s*I\s+(?:can|will|am|have)'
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
    for i, line in enumerate(lines):
        for user in user_matches:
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
    userSkills: List[str],
    currentLoad: int
) -> Dict[str, Any]:
    """
    Suggest task allocation based on task description, user skills, and current workload.
    """
    # Simple scoring logic
    score = 100 - currentLoad  # Lower load = higher score
    
    # Check skill match
    task_lower = taskDescription.lower()
    skill_match = any(skill.lower() in task_lower for skill in userSkills)
    if skill_match:
        score += 20
    
    return {
        "taskDescription": taskDescription,
        "recommended": score > 50,
        "score": score,
        "reason": f"Score: {score} (load: {currentLoad}, skills match: {skill_match})",
    }

