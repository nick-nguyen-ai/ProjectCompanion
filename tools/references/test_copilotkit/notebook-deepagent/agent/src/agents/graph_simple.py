from typing import Annotated, List, Dict, Any
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from copilotkit import CopilotKitState
from langchain_openai import ChatOpenAI

class NotebookAgentState(CopilotKitState):
    messages: Annotated[List[BaseMessage], add_messages] = []
    tasks: List[Dict[str, Any]] = []

async def chatbot(state: NotebookAgentState):
    model = ChatOpenAI(model="gpt-4o")
    messages = state.get("messages", [])
    response = await model.ainvoke(messages)
    return {"messages": [response]}

def create_workflow():
    workflow = StateGraph(NotebookAgentState)
    workflow.add_node("chatbot", chatbot)
    workflow.set_entry_point("chatbot")
    workflow.add_edge("chatbot", END)
    return workflow.compile()
