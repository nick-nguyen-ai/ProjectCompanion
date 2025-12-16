from typing import List, Dict, Any, Annotated
from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage
from copilotkit import CopilotKitState


class NotebookAgentState(CopilotKitState):
    """State for the notebook agent workflow - extends CopilotKitState"""
    messages: Annotated[List[BaseMessage], add_messages]
    projectName: str = "AIGMV Notebook Project"
    projectDescription: str = "Project management powered by LangChain LangGraph"
    users: List[Dict[str, Any]] = []
    tasks: List[Dict[str, Any]] = []
    conversation: str = ""
    proposedAllocations: List[Dict[str, Any]] = []

