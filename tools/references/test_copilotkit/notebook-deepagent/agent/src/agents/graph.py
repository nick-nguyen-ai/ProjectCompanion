import logging
import re
from typing import Any, Dict, List, Annotated, Literal
from typing_extensions import TypedDict

from langchain_core.messages import SystemMessage, AIMessage, ToolMessage, BaseMessage, HumanMessage
from langchain_core.runnables import RunnableConfig
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import StateGraph, END, START
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode
from copilotkit import CopilotKitState

from ..tools.task_tools import create_task, update_task_status, assign_task, get_user_skills
from ..tools.allocation_tools import analyze_conversation, suggest_allocation
from ..util import should_route_to_tool_node

# Set up logging
logger = logging.getLogger(__name__)

# --- State Definition ---

class NotebookAgentState(CopilotKitState):
    """State for the notebook agent workflow - extends CopilotKitState"""
    messages: Annotated[List[BaseMessage], add_messages] = []
    projectName: str = "AIGMV Notebook Project"
    projectDescription: str = "Project management powered by LangChain DeepAgent"
    users: List[Dict[str, Any]] = []
    tasks: List[Dict[str, Any]] = []
    tools: List[Any] = []  # Frontend tools list
    next_agent: str = "supervisor" # Track which agent should act next
    sender: str = "supervisor" # Track who sent the last message/tool call


# --- Tools Lists ---
task_tools = [create_task, update_task_status, assign_task]
allocation_tools = [analyze_conversation, suggest_allocation, get_user_skills]
all_backend_tools = task_tools + allocation_tools

# --- Custom Tool Node with State Update ---
def tool_node_with_state_update(state: NotebookAgentState) -> Dict[str, Any]:
    """
    Custom tool node that executes tools and updates state accordingly.
    """
    try:
        current_tasks = list(state.get("tasks", []))
        updated_tasks = [t.copy() if isinstance(t, dict) else t for t in current_tasks]
        
        messages = state.get("messages", [])
        tool_calls_to_process = []
        
        if messages:
            last_message = messages[-1]
            if hasattr(last_message, 'tool_calls') and last_message.tool_calls:
                tool_calls_to_process = last_message.tool_calls
        
        # Execute tools
        try:
            tool_node = ToolNode(tools=all_backend_tools)
            tool_results = tool_node.invoke(state)
        except Exception as e:
            logger.error(f"Error executing tools: {e}", exc_info=True)
            error_msg = ToolMessage(content=f"Error: {str(e)}", tool_call_id="error")
            return {"messages": [error_msg]}
        
        # Process state updates
        for tool_call in tool_calls_to_process:
            tool_name = tool_call.get("name")
            tool_args = tool_call.get("args")
            
            if tool_name == "create_task":
                existing_ids = [int(t.get("id", 0)) for t in updated_tasks]
                new_id = max(existing_ids, default=0) + 1
                new_task = {
                    "id": new_id,
                    "name": tool_args.get("name", "New Task"),
                    "description": tool_args.get("description", ""),
                    "status": tool_args.get("status", "todo"),
                    "assignedTo": tool_args.get("assignedTo", 1),
                }
                updated_tasks.append(new_task)
            elif tool_name == "update_task_status":
                task_id = int(tool_args.get("taskId"))
                new_status = tool_args.get("status")
                for task in updated_tasks:
                    if int(task.get("id")) == task_id:
                        task["status"] = new_status
                        break
            elif tool_name == "assign_task":
                task_id = int(tool_args.get("taskId"))
                user_id = int(tool_args.get("userId"))
                for task in updated_tasks:
                    if int(task.get("id")) == task_id:
                        task["assignedTo"] = user_id
                        break
        
        # Return to the sender (the agent that called the tool)
        sender = state.get("sender", "supervisor")
        return {
            "messages": tool_results.get("messages", []),
            "tasks": updated_tasks,
            "next_agent": sender
        }
    except Exception as e:
        logger.error(f"Error in tool_node: {e}", exc_info=True)
        return {"messages": [ToolMessage(content=f"Error: {str(e)}", tool_call_id="error")]}


# --- Agents ---

async def supervisor_node(state: NotebookAgentState, config: RunnableConfig) -> Dict[str, Any]:
    """
    Supervisor agent that routes requests to sub-agents.
    """
    model = ChatOpenAI(model="gpt-4o")
    
    system_prompt = """You are a Supervisor Agent for a project management system.
Your goal is to route the user's request to the appropriate sub-agent:
1. 'task_manager': For creating tasks, updating status, or assigning tasks.
2. 'allocator': For analyzing conversations, suggesting allocations, or checking user skills.

If the user's request is general or a greeting, you can respond directly.
"""
    
    @tool
    def route_to_agent(agent_name: Literal["task_manager", "allocator"]) -> str:
        """Route the request to a specific agent."""
        return agent_name

    model_with_tools = model.bind_tools([route_to_agent])
    
    messages = state.get("messages", [])
    response = await model_with_tools.ainvoke([SystemMessage(content=system_prompt)] + messages, config)
    
    # Check for routing tool call
    if hasattr(response, 'tool_calls') and response.tool_calls:
        tool_call = response.tool_calls[0]
        if tool_call['name'] == 'route_to_agent':
            target = tool_call['args']['agent_name']
            # We add the AIMessage but we don't execute the tool (it's virtual)
            # We just set next_agent
            return {"messages": [response], "next_agent": target, "sender": "supervisor"}
    
    # If no routing, just return the response (direct answer)
    return {"messages": [response], "next_agent": "__end__", "sender": "supervisor"}


async def task_manager_node(state: NotebookAgentState, config: RunnableConfig) -> Dict[str, Any]:
    """
    Task Manager sub-agent.
    """
    model = ChatOpenAI(model="gpt-4o")
    model_with_tools = model.bind_tools(task_tools)
    
    current_tasks = state.get("tasks", [])
    tasks_context = "\n".join([f"- Task {t.get('id')}: {t.get('name')} ({t.get('status')}) assigned to {t.get('assignedTo')}" for t in current_tasks])
    
    system_prompt = f"""You are the Task Manager. You handle task creation, updates, and assignments.
Current Tasks:
{tasks_context}

Use the available tools to modify the board.
"""
    
    messages = state.get("messages", [])
    response = await model_with_tools.ainvoke([SystemMessage(content=system_prompt)] + messages, config)
    
    if hasattr(response, 'tool_calls') and response.tool_calls:
        # Route to tool node, and set sender so it comes back here
        return {"messages": [response], "next_agent": "tool_node", "sender": "task_manager"}
    
    # If no tool calls (or after tool execution), we are done
    return {"messages": [response], "next_agent": "__end__", "sender": "task_manager"}


async def allocator_node(state: NotebookAgentState, config: RunnableConfig) -> Dict[str, Any]:
    """
    Allocator sub-agent.
    """
    model = ChatOpenAI(model="gpt-4o")
    model_with_tools = model.bind_tools(allocation_tools)
    
    system_prompt = """You are the Allocator. You analyze conversations and suggest task allocations.
Use your tools to analyze text or get user skills.
"""
    
    messages = state.get("messages", [])
    response = await model_with_tools.ainvoke([SystemMessage(content=system_prompt)] + messages, config)
    
    if hasattr(response, 'tool_calls') and response.tool_calls:
        return {"messages": [response], "next_agent": "tool_node", "sender": "allocator"}
    
    return {"messages": [response], "next_agent": "__end__", "sender": "allocator"}


# --- Workflow ---

def create_workflow():
    workflow = StateGraph(NotebookAgentState)
    
    workflow.add_node("supervisor", supervisor_node)
    workflow.add_node("task_manager", task_manager_node)
    workflow.add_node("allocator", allocator_node)
    workflow.add_node("tool_node", tool_node_with_state_update)
    
    workflow.set_entry_point("supervisor")
    
    # Conditional edges
    def route_supervisor(state):
        return state.get("next_agent", "__end__")
    
    workflow.add_conditional_edges(
        "supervisor",
        route_supervisor,
        {
            "task_manager": "task_manager",
            "allocator": "allocator",
            "__end__": END,
            "supervisor": "supervisor"
        }
    )
    
    def route_subagent(state):
        return state.get("next_agent", "__end__")
    
    workflow.add_conditional_edges(
        "task_manager",
        route_subagent,
        {
            "tool_node": "tool_node",
            "__end__": END
        }
    )
    
    workflow.add_conditional_edges(
        "allocator",
        route_subagent,
        {
            "tool_node": "tool_node",
            "__end__": END
        }
    )
    
    # Tool node routes back to the sender (task_manager, allocator, or supervisor)
    def route_tool(state):
        return state.get("next_agent", "supervisor")
        
    workflow.add_conditional_edges(
        "tool_node",
        route_tool,
        {
            "task_manager": "task_manager",
            "allocator": "allocator",
            "supervisor": "supervisor",
            "__end__": END
        }
    )
    
    checkpointer = MemorySaver()
    return workflow.compile(checkpointer=checkpointer)
