"""
LangGraph workflow for Task Agent
Uses CopilotKitState pattern with Command routing like with-langgraph-fastapi
Adapted for AIGMV Notebook with Task_ID format and team member names
"""
import logging
import re
from typing import Any, Dict, List, Annotated
from typing_extensions import Literal

from pydantic import BaseModel, Field
from langchain_core.messages import SystemMessage, AIMessage, ToolMessage, BaseMessage
from langchain_core.runnables import RunnableConfig
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import StateGraph
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode
from langgraph.types import Command
from copilotkit import CopilotKitState

from src.util import should_route_to_tool_node
from src.tools.task_tools import create_task, update_task_status, assign_task, get_user_skills
from src.tools.allocation_tools import analyze_conversation, suggest_allocation

# Set up logging
logger = logging.getLogger(__name__)


# --- State Definition ---

class NotebookAgentState(CopilotKitState):
    """State for the notebook agent workflow - extends CopilotKitState"""
    messages: Annotated[List[BaseMessage], add_messages] = []
    projectName: str = "ChatEval Validation Project"
    projectDescription: str = "Agentic Model Validation Platform"
    team_members: List[Dict[str, Any]] = []  # Changed from 'users' to match frontend
    tasks: List[Dict[str, Any]] = []
    tools: List[Any] = []  # Frontend tools list


# Define backend tools
backend_tools = [
    create_task,
    update_task_status,
    assign_task,
    get_user_skills,
    analyze_conversation,
    suggest_allocation,
]


# --- Nodes ---

def tool_node_with_state_update(state: NotebookAgentState) -> Dict[str, Any]:
    """
    Custom tool node that executes tools and updates state accordingly.
    This handles state updates for tasks, users, etc.
    Adapted for Task_ID format ("T001", "T002") and team member names.
    """
    try:
        # Get current state
        current_tasks = list(state.get("tasks", []))
        updated_tasks = [t.copy() if isinstance(t, dict) else t for t in current_tasks]  # Ensure we copy dicts
        current_users = list(state.get("team_members", []))
        
        # Get the last message which should contain tool calls
        messages = state.get("messages", [])
        tool_calls_to_process = []
        
        if messages:
            last_message = messages[-1]
            if hasattr(last_message, 'tool_calls') and last_message.tool_calls:
                tool_calls_to_process = last_message.tool_calls
        
        # Execute tools using ToolNode
        try:
            tool_node = ToolNode(tools=backend_tools)
            tool_results = tool_node.invoke(state)
        except Exception as e:
            logger.error(f"Error executing tools: {e}", exc_info=True)
            # Return error message instead of crashing
            error_msg = ToolMessage(
                content=f"Error executing tool: {str(e)}",
                tool_call_id="error"
            )
            return {"messages": [error_msg]}
        
        # Process tool calls to update state
        for tool_call in tool_calls_to_process:
            tool_name = tool_call.get("name") if isinstance(tool_call, dict) else getattr(tool_call, "name", None)
            tool_args = tool_call.get("args") if isinstance(tool_call, dict) else getattr(tool_call, "args", {})
            
            # Update state based on tool
            if tool_name == "create_task":
                # Create new task - generate Task_ID
                existing_ids = [t.get("Task_ID", "") for t in updated_tasks if t.get("Task_ID", "").startswith("T")]
                if existing_ids:
                    # Extract numeric part and find max
                    max_num = 0
                    for task_id in existing_ids:
                        if task_id.startswith("T") and len(task_id) > 1:
                            try:
                                num = int(task_id[1:])
                                max_num = max(max_num, num)
                            except ValueError:
                                pass
                    new_id = f"T{max_num + 1:03d}"
                else:
                    new_id = "T001"
                
                owner_name = tool_args.get("assignedTo", "Louis")
                # Find role from team members
                owner_role = "manager"
                for member in current_users:
                    if member.get("name") == owner_name:
                        owner_role = member.get("role", "manager")
                        break
                
                # Map status from tool format to our format
                status = tool_args.get("status", "pending")
                if status == "todo":
                    status = "pending"
                elif status == "in-progress":
                    status = "in_progress"
                elif status == "done":
                    status = "completed"
                
                new_task = {
                    "Task_ID": new_id,
                    "Task_Name": tool_args.get("name", "New Task"),
                    "Owner": owner_name,
                    "Role": owner_role,
                    "Category": tool_args.get("category", "Planning"),
                    "Priority": tool_args.get("priority", "Medium"),
                    "Status": status,
                    "Progress_Percent": 0 if status == "pending" else (50 if status == "in_progress" else 100),
                    "Description": tool_args.get("description", ""),
                }
                updated_tasks.append(new_task)
                
            elif tool_name == "update_task_status":
                # Update task status
                task_id = tool_args.get("taskId")
                new_status = tool_args.get("status", "pending")
                # Map status if needed
                if new_status == "todo":
                    new_status = "pending"
                elif new_status == "in-progress":
                    new_status = "in_progress"
                elif new_status == "done":
                    new_status = "completed"
                
                for task in updated_tasks:
                    if task.get("Task_ID") == task_id:
                        task["Status"] = new_status
                        # Update progress percent based on status
                        if new_status == "pending":
                            task["Progress_Percent"] = 0
                        elif new_status == "in_progress":
                            task["Progress_Percent"] = 50
                        elif new_status == "completed":
                            task["Progress_Percent"] = 100
                        break
                        
            elif tool_name == "assign_task":
                # Assign task to team member
                task_id = tool_args.get("taskId")
                owner_name = tool_args.get("assignedTo")
                # Find role from team members
                owner_role = "manager"
                for member in current_users:
                    if member.get("name") == owner_name:
                        owner_role = member.get("role", "manager")
                        break
                
                for task in updated_tasks:
                    if task.get("Task_ID") == task_id:
                        task["Owner"] = owner_name
                        task["Role"] = owner_role
                        break
        
        # Return updated state
        result = {"messages": tool_results.get("messages", [])}
        # Always update tasks if we processed tools, to ensure sync
        result["tasks"] = updated_tasks
        
        return result
    except Exception as e:
        # Catch any unhandled exceptions to prevent server crash
        logger.error(f"Error in tool_node_with_state_update: {e}", exc_info=True)
        error_msg = ToolMessage(
            content=f"Error processing tool execution: {str(e)}",
            tool_call_id="error"
        )
        return {"messages": [error_msg]}


async def chat_node(
    state: NotebookAgentState, config: RunnableConfig
) -> Command[Literal["tool_node", "__end__"]]:
    """
    Standard chat node based on the ReAct design pattern.
    Processes user messages and routes to tools when needed.
    Also handles state updates after tool execution.
    """
    try:
        # 1. Define the model
        model = ChatOpenAI(model="gpt-4o")

        # 2. Bind the tools to the model
        fe_tools = state.get("tools", [])
        model_with_tools = model.bind_tools(
            [
                *fe_tools,
                *backend_tools,
            ]
        )

        # 3. Get messages from state, default to empty list if not present
        messages = state.get("messages", [])
        if not messages:
            # If no messages, return a greeting
            greeting = AIMessage(
                content="Hello! I'm your task assistant for the ChatEval Validation Project. I can help you manage tasks, assign them to team members (Louis, Nick, Emily), update task status, or analyze conversations. Try asking me to 'Create a new task to review PRD assigned to Emily' or 'Move task T005 to in-progress'!"
            )
            return Command(goto="__end__", update={"messages": [greeting]})

        # 4. Check if we're coming back from tool execution
        # If the last message has tool calls, we need to process the tool results
        last_message = messages[-1] if messages else None
        if last_message and hasattr(last_message, 'tool_calls') and last_message.tool_calls:
            # We're processing tool results, continue to tool node
            pass

        # 5. Define the system message
        current_tasks = state.get("tasks", [])
        current_users = state.get("team_members", [])
        project_name = state.get("projectName", "ChatEval Validation Project")
        
        # Build user and task context for the system message
        users_context = "\n".join([f"- {u.get('name', 'Unknown')} (Role: {u.get('role', 'Unknown')}, Skills: {', '.join(u.get('skills', [])[:3])})" for u in current_users[:5]])
        tasks_context = "\n".join([f"- {t.get('Task_ID', '?')}: {t.get('Task_Name', 'Unknown')} ({t.get('Status', 'unknown')}) - Owner: {t.get('Owner', '?')}" for t in current_tasks[:10]])
        
        system_message = SystemMessage(
            content=f"""You are a task management assistant for the ChatEval Validation Project.

In your working memory, you have access to:
- Project name: {project_name}
- Team members ({len(current_users)} total):
{users_context if users_context else "  (No team members yet)"}
- Tasks ({len(current_tasks)} total):
{tasks_context if tasks_context else "  (No tasks yet)"}

When responding to the user, never refer to these updates as "memory" or "working memory".
Instead, just refer to it generically as "updates" to the "board" or "tasks".

It is your job to help manage tasks for the validation project. You should bias towards
planning things that are not already on the board with minimal input from the user.

If the user asks you to plan a task that is large, break it down into smaller tasks and 
make those as tasks on the board.

When the user asks you to:
- Create a task: Use the create_task tool with name, description, assignedTo (team member name like "Louis", "Nick", or "Emily"), status ("pending", "in_progress", or "completed"), category, and priority
- Update task status: Use the update_task_status tool with taskId (like "T001", "T002") and status ("pending", "in_progress", or "completed")
- Assign a task to someone: Use the assign_task tool with taskId (like "T001") and assignedTo (team member name)
- Analyze a conversation: Use the analyze_conversation tool

IMPORTANT: 
- Task IDs are strings like "T001", "T002", etc.
- Team member names are: "Louis" (manager), "Nick" (validator), "Emily" (engineer)
- Status values are: "pending", "in_progress", "completed"
- After calling tools, you should acknowledge what was done and confirm the board has been updated.
- Always use the appropriate tools to update the board. The board will update automatically."""
        )

        # 6. Run the model to generate a response
        try:
            response = await model_with_tools.ainvoke(
                [
                    system_message,
                    *messages,
                ],
                config,
            )
        except Exception as e:
            logger.error(f"Error invoking LLM: {e}", exc_info=True)
            error_msg = AIMessage(
                content=f"I encountered an error while processing your request: {str(e)}. Please try again or check your OpenAI API key."
            )
            return Command(goto="__end__", update={"messages": [error_msg]})

        # 7. Check for tool calls and route accordingly
        try:
            tool_calls = getattr(response, 'tool_calls', []) or []
            if tool_calls and should_route_to_tool_node(tool_calls, fe_tools):
                return Command(goto="tool_node", update={"messages": [response]})

            # 8. We've handled all tool calls, so we can end the graph.
            return Command(goto="__end__", update={"messages": [response]})
        except Exception as e:
            logger.error(f"Error processing tool calls: {e}", exc_info=True)
            # Return response even if tool call processing fails
            return Command(goto="__end__", update={"messages": [response]})
    except Exception as e:
        # Log error and return a friendly error message
        logger.error(f"Error in chat_node: {e}", exc_info=True)
        error_msg = AIMessage(
            content=f"I encountered an error: {str(e)}. Please try again."
        )
        return Command(goto="__end__", update={"messages": [error_msg]})


# Build the workflow graph
def create_workflow():
    """Create and compile the LangGraph workflow"""
    # Create the state graph
    workflow = StateGraph(NotebookAgentState)
    
    # Add chat node (processes messages with LLM)
    workflow.add_node("chat_node", chat_node)
    
    # Add tools node (executes tool calls and updates state)
    workflow.add_node("tool_node", tool_node_with_state_update)
    
    # Set entry point to chat_node
    workflow.set_entry_point("chat_node")
    
    # Tools node loops back to chat_node to continue conversation
    workflow.add_edge("tool_node", "chat_node")
    
    # Use MemorySaver for state persistence (required by CopilotKit)
    checkpointer = MemorySaver()
    return workflow.compile(checkpointer=checkpointer)

graph = create_workflow()

