"""
LangGraph workflow for Notebook Agent
Uses CopilotKitState pattern with Command routing
"""
import logging
from typing import Any, Dict, Literal
from langchain_core.messages import SystemMessage, AIMessage, ToolMessage
from langchain_core.runnables import RunnableConfig
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import StateGraph
from langgraph.prebuilt import ToolNode
from langgraph.types import Command

from .state import NotebookAgentState
from ..tools.task_tools import (
    create_task,
    update_task_status,
    assign_task,
    get_user_skills,
    analyze_conversation,
    suggest_allocation,
)
from ..util import should_route_to_tool_node

logger = logging.getLogger(__name__)

# Define backend tools
backend_tools = [
    create_task,
    update_task_status,
    assign_task,
    get_user_skills,
    analyze_conversation,
    suggest_allocation,
]


def tool_node_with_state_update(state: NotebookAgentState) -> Dict[str, Any]:
    """
    Custom tool node that executes tools and updates state accordingly.
    This handles state updates for tasks when tools are called.
    """
    try:
        # Get current state
        current_tasks = list(state.get("tasks", []))
        updated_tasks = [t.copy() if isinstance(t, dict) else t for t in current_tasks]
        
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
                    # Extract numbers from existing IDs (e.g., "T001" -> 1)
                    max_num = max([int(id[1:]) for id in existing_ids if id[1:].isdigit()], default=0)
                    new_id = f"T{max_num + 1:03d}"
                else:
                    new_id = "T001"
                
                # Get team member role from state
                owner_name = tool_args.get("assignedTo", "Louis")
                team_members = state.get("team_members", [])
                owner_role = "manager"
                for member in team_members:
                    if member.get("name") == owner_name:
                        owner_role = member.get("role", "manager")
                        break
                
                new_task = {
                    "Task_ID": new_id,
                    "Task_Name": tool_args.get("name", "New Task"),
                    "Owner": owner_name,
                    "Role": owner_role,
                    "Category": tool_args.get("category", "Planning"),
                    "Priority": tool_args.get("priority", "Medium"),
                    "Status": tool_args.get("status", "pending"),
                    "Start_Date": "",
                    "Target_Date": "",
                    "Completed_Date": "",
                    "Progress_Percent": 0 if tool_args.get("status") == "pending" else (50 if tool_args.get("status") == "in_progress" else 100),
                    "Estimated_Hours": None,
                    "Actual_Hours": None,
                    "Dependencies": "",
                    "Notes": tool_args.get("description", ""),
                }
                updated_tasks.append(new_task)
                
            elif tool_name == "update_task_status":
                # Update task status
                task_id = tool_args.get("taskId", "")
                new_status = tool_args.get("status", "pending")
                
                # Map status values
                status_map = {
                    "pending": "pending",
                    "in_progress": "in_progress",
                    "completed": "completed"
                }
                mapped_status = status_map.get(new_status, new_status)
                
                for task in updated_tasks:
                    if task.get("Task_ID") == task_id:
                        task["Status"] = mapped_status
                        if mapped_status == "completed":
                            task["Progress_Percent"] = 100
                        elif mapped_status == "in_progress":
                            task["Progress_Percent"] = max(task.get("Progress_Percent", 0), 50)
                        break
                        
            elif tool_name == "assign_task":
                # Assign task to team member
                task_id = tool_args.get("taskId", "")
                owner_name = tool_args.get("ownerName", "Louis")
                
                # Get team member role from state
                team_members = state.get("team_members", [])
                owner_role = "manager"
                for member in team_members:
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
        logger.error(f"Error in tool_node_with_state_update: {e}", exc_info=True)
        error_msg = ToolMessage(
            content=f"Error processing tool execution: {str(e)}",
            tool_call_id="error"
        )
        return {"messages": [error_msg]}


async def chat_node(
    state: NotebookAgentState,
    config: RunnableConfig
) -> Command[Literal["tool_node", "__end__"]]:
    """
    Standard chat node based on the ReAct design pattern.
    Processes user messages and routes to tools when needed.
    """
    try:
        # 1. Define the model
        model = ChatOpenAI(model="gpt-4o", temperature=0)
        
        # 2. Bind the tools to the model
        fe_tools = state.get("tools", [])
        model_with_tools = model.bind_tools(
            [
                *fe_tools,
                *backend_tools,
            ]
        )
        
        # 3. Get messages from state
        messages = state.get("messages", [])
        if not messages:
            # If no messages, return a greeting
            greeting = AIMessage(
                content="Hello! I'm your AIGMV Notebook assistant powered by LangGraph. I can help with task allocation and project management for the ChatEval Validation Project. You can ask me to create tasks, assign them to team members (Louis, Nick, or Emily), update task status, or analyze conversations to allocate tasks. Try asking me to create a task or update the project!"
            )
            return Command(goto="__end__", update={"messages": [greeting]})
        
        # 4. Define the system message with context
        current_tasks = state.get("tasks", [])
        current_team_members = state.get("team_members", [])
        project_name = state.get("project_name", "ChatEval Validation Project")
        
        # Build team member context
        team_context = "\n".join([
            f"- {m.get('name', 'Unknown')} ({m.get('role', 'Unknown')}): {', '.join(m.get('skills', []))}"
            for m in current_team_members[:10]
        ])
        
        # Build task context
        tasks_context = "\n".join([
            f"- {t.get('Task_ID', '?')}: {t.get('Task_Name', 'Unknown')} ({t.get('Status', 'unknown')}) - Assigned to {t.get('Owner', '?')}"
            for t in current_tasks[:10]
        ])
        
        system_message = SystemMessage(
            content=f"""You are a project manager helping manage the "{project_name}" validation project.

In your working memory, you have access to:
- Project name: {project_name}
- Team members ({len(current_team_members)} total):
{team_context if team_context else "  - Louis (manager): project_management, reporting, policy_interpretation\n  - Nick (validator): llm_evaluation, rag_testing, safety_validation\n  - Emily (engineer): code_review, performance_testing, ml_engineering"}
- Tasks ({len(current_tasks)} total):
{tasks_context if tasks_context else "  (No tasks yet)"}

When responding to the user, never refer to these updates as "memory" or "working memory".
Instead, just refer to it generically as "updates" to the "board" or "tasks".

It is your job to help manage tasks for this validation project. You should:
- Create tasks when asked, assigning them to appropriate team members (Louis, Nick, or Emily)
- Update task status when requested (pending, in_progress, completed)
- Assign tasks to team members based on their skills and roles
- Analyze conversations to extract task assignments

When the user asks you to:
- Create a task: Use the create_task tool with name, description, assignedTo (team member name: "Louis", "Nick", or "Emily"), category, priority, and status
- Update task status: Use the update_task_status tool with taskId (e.g., "T001") and status ("pending", "in_progress", or "completed")
- Assign a task to someone: Use the assign_task tool with taskId and ownerName ("Louis", "Nick", or "Emily")
- Analyze a conversation: Use the analyze_conversation tool

Task categories: Planning, Management, Analysis, Testing, Reporting, Communication
Task priorities: Low, Medium, High
Task statuses: pending, in_progress, completed

IMPORTANT: After calling tools, you should acknowledge what was done and confirm the board has been updated.
Always use the appropriate tools to update the board. The board will update automatically."""
        )
        
        # 5. Run the model to generate a response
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
        
        # 6. Check for tool calls and route accordingly
        try:
            tool_calls = getattr(response, 'tool_calls', []) or []
            if tool_calls and should_route_to_tool_node(tool_calls, fe_tools):
                return Command(goto="tool_node", update={"messages": [response]})
            
            # 7. No tool calls, end the graph
            return Command(goto="__end__", update={"messages": [response]})
        except Exception as e:
            logger.error(f"Error processing tool calls: {e}", exc_info=True)
            return Command(goto="__end__", update={"messages": [response]})
    except Exception as e:
        logger.error(f"Error in chat_node: {e}", exc_info=True)
        error_msg = AIMessage(
            content=f"I encountered an error: {str(e)}. Please try again."
        )
        return Command(goto="__end__", update={"messages": [error_msg]})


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

