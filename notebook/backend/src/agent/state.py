"""
State schema for Notebook Agent
Extends CopilotKitState with tasks and team members
"""
from typing import List, Dict, Any, Annotated
from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage
from copilotkit import CopilotKitState


class NotebookAgentState(CopilotKitState):
    """
    State for the notebook agent workflow - extends CopilotKitState.
    
    This state automatically syncs to the frontend via CopilotKit.
    """
    messages: Annotated[List[BaseMessage], add_messages] = []
    
    # Project context
    project_name: str = "ChatEval Validation Project"
    project_description: str = "Validation of ChatEval multi-agent LLM evaluation system"
    
    # Team members (from context_ledger.json)
    team_members: List[Dict[str, Any]] = []
    
    # Tasks (from Master_Schedule.csv, updated by tools)
    tasks: List[Dict[str, Any]] = []

