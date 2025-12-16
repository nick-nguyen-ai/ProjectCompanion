"""
Notebook Agent - LangChain DeepAgent implementation
"""
from langchain_openai import ChatOpenAI
from langchain_deepagents import create_deep_agent
from langchain_deepagents.middleware import (
    TodoListMiddleware,
    FilesystemMiddleware,
    SubAgentMiddleware,
)
from langchain_core.messages import HumanMessage
from ..state.schemas import AgentState
from ..tools.task_tools import create_task, update_task_status, assign_task, get_user_skills
from ..tools.allocation_tools import analyze_conversation, suggest_allocation
import os


def create_notebook_agent():
    """Create the notebook DeepAgent with middleware and tools"""
    
    # Initialize LLM
    llm = ChatOpenAI(
        model="gpt-4o",
        temperature=0.7,
        api_key=os.getenv("OPENAI_API_KEY"),
    )
    
    # Define tools
    tools = [
        create_task,
        update_task_status,
        assign_task,
        get_user_skills,
        analyze_conversation,
        suggest_allocation,
    ]
    
    # Create DeepAgent with middleware
    agent = create_deep_agent(
        llm=llm,
        tools=tools,
        middleware=[
            TodoListMiddleware(),
            FilesystemMiddleware(),
            SubAgentMiddleware(),
        ],
        system_message="""You are a helpful project management assistant powered by DeepAgent.
        
Your capabilities include:
- Analyzing conversations to extract task assignments
- Proposing task allocations based on user skills and workload
- Managing project tasks and user assignments
- Providing insights on project status

When a user provides a conversation about task assignments:
1. Analyze the conversation to extract tasks and assignments
2. Propose allocations based on the conversation content
3. Create tasks and assign them to appropriate users

Always be helpful and provide clear explanations of your actions.""",
    )
    
    return agent


# Create the agent instance
notebook_agent = create_notebook_agent()

