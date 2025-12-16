"""
LangGraph workflow for Notebook Agent
Uses CopilotKitState pattern with Command routing like with-langgraph-fastapi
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

# Set up logging
logger = logging.getLogger(__name__)


# --- State Definition ---

class NotebookAgentState(CopilotKitState):
    """State for the notebook agent workflow - extends CopilotKitState"""
    messages: Annotated[List[BaseMessage], add_messages] = []
    projectName: str = "AIGMV Notebook Project"
    projectDescription: str = "Project management powered by LangChain LangGraph"
    users: List[Dict[str, Any]] = []
    tasks: List[Dict[str, Any]] = []
    tools: List[Any] = []  # Frontend tools list


# --- Tools Definition ---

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
    
    # Pattern to find user assignments
    assignment_pattern = r'([A-Z][a-z]+\s+[A-Z][a-z]+):\s*I\s+(?:can|will|am|have)'
    user_matches = re.findall(assignment_pattern, conversation)
    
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
    """
    try:
        # Get current state
        current_tasks = list(state.get("tasks", []))
        updated_tasks = [t.copy() if isinstance(t, dict) else t for t in current_tasks] # Ensure we copy dicts
        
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
                # Create new task
                # Handle ID generation safely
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
                # Update task status
                task_id = int(tool_args.get("taskId"))
                new_status = tool_args.get("status")
                for task in updated_tasks:
                    if int(task.get("id")) == task_id:
                        task["status"] = new_status
                        break
                        
            elif tool_name == "assign_task":
                # Assign task to user
                task_id = int(tool_args.get("taskId"))
                user_id = int(tool_args.get("userId"))
                for task in updated_tasks:
                    if int(task.get("id")) == task_id:
                        task["assignedTo"] = user_id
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
                content="Hello! I'm your notebook assistant powered by LangGraph. I can help with task allocation and project management. You can ask me to create tasks, assign them to team members, update task status, or analyze conversations to allocate tasks. Try asking me to create a task or update the project!"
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
        current_users = state.get("users", [])
        project_name = state.get("projectName", "AIGMV Notebook Project")
        
        # Build user and task context for the system message
        users_context = "\n".join([f"- {u.get('name', 'Unknown')} (ID: {u.get('id', '?')}, Role: {u.get('role', 'Unknown')})" for u in current_users[:5]])
        tasks_context = "\n".join([f"- Task {t.get('id', '?')}: {t.get('name', 'Unknown')} ({t.get('status', 'unknown')}) - Assigned to user {t.get('assignedTo', '?')}" for t in current_tasks[:10]])
        
        system_message = SystemMessage(
            content=f"""You are a product manager at CopilotKit helping manage a project called "{project_name}".

In your working memory, you have access to:
- Project name: {project_name}
- Users/Team members ({len(current_users)} total):
{users_context if users_context else "  (No users yet)"}
- Tasks ({len(current_tasks)} total):
{tasks_context if tasks_context else "  (No tasks yet)"}

When responding to the user, never refer to these updates as "memory" or "working memory".
Instead, just refer to it generically as "updates" to the "board" or "tasks".

It is your job to plan things that the user asks for. You should bias towards
planning things that are not already on the board with minimal input from the user.

If the user asks you to plan a task that is large, break it down into smaller tasks and 
make those as tasks on the board.

When the user asks you to:
- Create a task: Use the create_task tool with name, description, assignedTo (user ID), and status
- Update task status: Use the update_task_status tool with taskId and status ("todo", "in-progress", or "done")
- Assign a task to someone: Use the assign_task tool with taskId and userId
- Analyze a conversation: Use the analyze_conversation tool

IMPORTANT: After calling tools, you should acknowledge what was done and confirm the board has been updated.
Always use the appropriate tools to update the board. The board will update automatically."""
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
