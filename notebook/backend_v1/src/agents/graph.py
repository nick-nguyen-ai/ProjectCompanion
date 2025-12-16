"""
LangGraph workflow for Task Agent
Uses CopilotKitState pattern with tools_condition routing
Adapted for AIGMV Notebook with Task_ID format and team member names
"""
import os
import logging
from typing import Dict, Any
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from langchain_core.messages import AIMessage
from langchain_core.runnables import RunnableConfig
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import ToolNode, tools_condition
from copilotkit import CopilotKitState
from ..state.schemas import NotebookAgentState
from ..tools.task_tools import create_task, update_task_status, assign_task, get_user_skills
from ..tools.allocation_tools import analyze_conversation, suggest_allocation

logger = logging.getLogger(__name__)


def chatbot(state: NotebookAgentState, config: RunnableConfig) -> Dict[str, Any]:
    """Process user messages with LLM and tools"""
    # Get messages from state
    messages = state.get("messages", [])
    logger.info(f"Chatbot called with {len(messages)} messages")
    
    # If no messages, return default greeting
    if not messages:
        logger.info("No messages, returning greeting")
        greeting = AIMessage(content="Hello! I'm your task assistant for the ChatEval Validation Project. I can help you manage tasks, assign them to team members (Louis, Nick, Emily), update task status, or analyze conversations. Try asking me to 'Create a new task to review PRD assigned to Emily' or 'Move task T005 to in-progress'!")
        return {"messages": [greeting]}
    
    # Initialize LLM with tools bound
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        logger.error("OPENAI_API_KEY not set")
        error_msg = AIMessage(content="Error: OPENAI_API_KEY is not set. Please configure it in the .env file.")
        return {"messages": [error_msg]}
    
    try:
        llm = ChatOpenAI(
            model="gpt-4o",
            temperature=0.7,
            api_key=api_key,
        )
        
        # Bind tools to LLM
        tools = [
            create_task,
            update_task_status,
            assign_task,
            get_user_skills,
            analyze_conversation,
            suggest_allocation,
        ]
        llm_with_tools = llm.bind_tools(tools)
        
        logger.info(f"Invoking LLM with {len(messages)} messages")
        # Invoke LLM with messages
        response = llm_with_tools.invoke(messages, config=config)
        logger.info(f"LLM response received: {type(response)}")
        
        # Ensure we return a list of messages
        if isinstance(response, list):
            return {"messages": response}
        else:
            return {"messages": [response]}
    except Exception as e:
        # Return error message if LLM call fails
        import traceback
        error_details = traceback.format_exc()
        logger.error(f"Error in chatbot: {str(e)}\n{error_details}")
        error_msg = AIMessage(content=f"I encountered an error: {str(e)}. Please check your OpenAI API key and try again.")
        return {"messages": [error_msg]}


def tool_node_with_state_update(state: NotebookAgentState) -> Dict[str, Any]:
    """
    Custom tool node that executes tools and updates state accordingly.
    Adapted for Task_ID format ("T001", "T002") and team member names.
    """
    try:
        # Get current state
        current_tasks = list(state.get("tasks", []))
        updated_tasks = [t.copy() if isinstance(t, dict) else t for t in current_tasks]
        current_users = list(state.get("team_members", []))
        
        # Get the last message which should contain tool calls
        messages = state.get("messages", [])
        tool_calls_to_process = []
        
        if messages:
            last_message = messages[-1]
            if hasattr(last_message, 'tool_calls') and last_message.tool_calls:
                tool_calls_to_process = last_message.tool_calls
        
        # Execute tools using ToolNode
        tools = [
            create_task,
            update_task_status,
            assign_task,
            get_user_skills,
            analyze_conversation,
            suggest_allocation,
        ]
        try:
            tool_node = ToolNode(tools=tools)
            tool_results = tool_node.invoke(state)
        except Exception as e:
            logger.error(f"Error executing tools: {e}", exc_info=True)
            error_msg = AIMessage(content=f"Error executing tool: {str(e)}")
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
        logger.error(f"Error in tool_node_with_state_update: {e}", exc_info=True)
        error_msg = AIMessage(content=f"Error processing tool execution: {str(e)}")
        return {"messages": [error_msg]}


# Build the workflow graph
def create_workflow():
    """Create and compile the LangGraph workflow"""
    # Define tools for ToolNode
    tools = [
        create_task,
        update_task_status,
        assign_task,
        get_user_skills,
        analyze_conversation,
        suggest_allocation,
    ]
    
    # Create the state graph
    workflow = StateGraph(NotebookAgentState)
    
    # Add chatbot node (processes messages with LLM)
    workflow.add_node("chatbot", chatbot)
    
    # Add tools node (executes tool calls and updates state)
    workflow.add_node("tools", tool_node_with_state_update)
    
    # Set entry point to chatbot
    workflow.set_entry_point("chatbot")
    
    # Conditional routing: if LLM wants to use tools, go to tools, otherwise end
    workflow.add_conditional_edges(
        "chatbot",
        tools_condition,
        {
            "tools": "tools",
            "__end__": END,
        },
    )
    
    # Tools node loops back to chatbot to continue conversation
    workflow.add_edge("tools", "chatbot")
    
    # Use MemorySaver for state persistence (required by CopilotKit)
    memory = MemorySaver()
    return workflow.compile(checkpointer=memory)

