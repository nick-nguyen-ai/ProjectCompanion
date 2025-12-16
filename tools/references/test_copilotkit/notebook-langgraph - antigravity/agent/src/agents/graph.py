"""
LangGraph workflow for Notebook Agent
Uses CopilotKitState pattern like the official CopilotKit examples
"""
import os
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


def chatbot(state: NotebookAgentState, config: RunnableConfig) -> Dict[str, Any]:
    """Process user messages with LLM and tools"""
    import logging
    logger = logging.getLogger(__name__)
    
    # Get messages from state
    messages = state.get("messages", [])
    logger.info(f"Chatbot called with {len(messages)} messages")
    
    # If no messages, return default greeting
    if not messages:
        logger.info("No messages, returning greeting")
        greeting = AIMessage(content="Hello! I'm your notebook assistant powered by LangGraph. I can help with task allocation and project management. Try asking me to analyze a conversation and allocate tasks!")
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
    
    # Add tools node (executes tool calls)
    workflow.add_node("tools", ToolNode(tools=tools))
    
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

