from typing import List, Dict, Any, Annotated
from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage
from copilotkit import CopilotKitState


class NotebookAgentState(CopilotKitState):
    """State for the notebook agent workflow - extends CopilotKitState"""
    messages: Annotated[List[BaseMessage], add_messages]
    projectName: str = "ChatEval Validation Project"
    projectDescription: str = "Agentic Model Validation Platform"
    team_members: List[Dict[str, Any]] = []  # Changed from 'users' to match frontend
    tasks: List[Dict[str, Any]] = []
    conversation: str = ""
    proposedAllocations: List[Dict[str, Any]] = []

