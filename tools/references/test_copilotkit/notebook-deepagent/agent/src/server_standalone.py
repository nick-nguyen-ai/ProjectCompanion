"""
Standalone FastAPI server exposing LangGraph agent for CopilotKit integration
This version works without the copilotkit Python package
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from langgraph.graph import StateGraph, END
from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.runnables import RunnableConfig
from typing import Dict, Any, List
import json
import os
from dotenv import load_dotenv

from .agents.graph import create_workflow, NotebookAgentState
from .state.schemas import AgentState

load_dotenv()

app = FastAPI(title="Notebook DeepAgent API")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify allowed origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create workflow
workflow = create_workflow()


@app.get("/")
async def root():
    return {"message": "Notebook DeepAgent API", "status": "running"}


@app.get("/health")
async def health():
    return {"status": "healthy"}


@app.post("/copilotkit/info")
async def copilotkit_info():
    """CopilotKit info endpoint - returns available agents and actions"""
    return {
        "agents": [
            {
                "name": "notebookAgent",
                "description": "Notebook project management agent powered by LangChain DeepAgent",
                "actions": [
                    {
                        "name": "create_task",
                        "description": "Create a new task in the project",
                        "parameters": {
                            "type": "object",
                            "properties": {
                                "name": {"type": "string"},
                                "description": {"type": "string"},
                                "status": {"type": "string", "enum": ["todo", "in-progress", "done"]},
                                "assignedTo": {"type": "number"}
                            }
                        }
                    },
                    {
                        "name": "analyze_conversation",
                        "description": "Analyze conversation to suggest task allocations",
                        "parameters": {
                            "type": "object",
                            "properties": {
                                "conversation": {"type": "string"}
                            }
                        }
                    }
                ]
            }
        ],
        "actions": []
    }


@app.post("/copilotkit/agents/state")
async def get_agent_state(request: Dict[str, Any]):
    """Get agent state for CopilotKit"""
    try:
        agent_name = request.get("agentName", "notebookAgent")
        thread_id = request.get("threadId", "default")

        # Return default state for the agent
        return {
            "agentName": agent_name,
            "threadId": thread_id,
            "threadExists": True,
            "state": {
                "projectName": "AIGMV Notebook Project",
                "projectDescription": "Project management powered by LangChain DeepAgent",
                "users": [],
                "tasks": [],
                "conversation": "",
                "proposedAllocations": []
            },
            "running": False,
            "messages": []
        }
    except Exception as e:
        print(f"Error in get_agent_state: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/copilotkit/agents/state/update")
async def update_agent_state(request: Dict[str, Any]):
    """Update agent state for CopilotKit"""
    try:
        agent_name = request.get("agentName", "notebookAgent")
        thread_id = request.get("threadId", "default")
        state = request.get("state", {})

        # In a real implementation, you would persist this state
        # For now, just acknowledge the update
        return {
            "agentName": agent_name,
            "threadId": thread_id,
            "state": state,
            "running": False
        }
    except Exception as e:
        print(f"Error in update_agent_state: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/copilotkit/agents/execute")
async def execute_agent(request: Dict[str, Any]):
    """Execute agent with message"""
    try:
        print(f"=== EXECUTE AGENT REQUEST ===")
        print(f"Full request body: {json.dumps(request, indent=2, default=str)}")

        # Handle both "name" and "agentName" for compatibility
        agent_name = request.get("name", request.get("agentName", "notebookAgent"))
        thread_id = request.get("threadId", "default")
        state_updates = request.get("state", {})

        # Extract messages from the messages array
        messages_array = request.get("messages", [])

        # Convert CopilotKit messages to LangChain messages
        lc_messages = []
        user_message_content = ""
        for msg in messages_array:
            content = msg.get("content", "")
            role = msg.get("role", "user")

            if role == "user":
                user_message_content = content  # Save the last user message
                lc_messages.append(HumanMessage(content=content))
            elif role == "assistant":
                lc_messages.append(AIMessage(content=content))
            elif role == "system":
                # Optionally handle system messages
                lc_messages.append(HumanMessage(content=content))

        print(f"Parsed - Agent: {agent_name}, Thread: {thread_id}")
        print(f"User message: '{user_message_content}'")
        print(f"Total messages: {len(lc_messages)}")

        # Prepare state
        agent_state: NotebookAgentState = {
            "messages": lc_messages,
            "projectName": state_updates.get("projectName", "AIGMV Notebook Project"),
            "projectDescription": state_updates.get("projectDescription", "Project management powered by LangChain DeepAgent"),
            "users": state_updates.get("users", []),
            "tasks": state_updates.get("tasks", []),
            "conversation": state_updates.get("conversation", user_message_content),
            "proposedAllocations": state_updates.get("proposedAllocations", []),
        }

        # Run workflow with config including thread_id for checkpointer
        config = RunnableConfig(
            configurable={
                "thread_id": thread_id
            }
        )
        result = await workflow.ainvoke(agent_state, config=config)

        print(f"\n=== WORKFLOW RESULT ===")
        print(f"Result keys: {result.keys()}")
        print(f"Number of messages in result: {len(result.get('messages', []))}")

        # Extract response
        result_messages = result.get("messages", [])
        response_content = ""

        if result_messages:
            last_message = result_messages[-1]
            if hasattr(last_message, "content"):
                response_content = last_message.content
            print(f"Last message type: {type(last_message)}")
            print(f"Last message content: {response_content[:200] if response_content else 'EMPTY'}")

        print(f"\n=== RETURNING RESPONSE ===")
        print(f"Response content: {response_content[:200] if response_content else 'Using default message'}")

        # Return execution result
        return {
            "agentName": agent_name,
            "threadId": thread_id,
            "running": False,
            "state": {
                "projectName": result.get("projectName", "AIGMV Notebook Project"),
                "projectDescription": result.get("projectDescription", "Project management powered by LangChain DeepAgent"),
                "users": result.get("users", []),
                "tasks": result.get("tasks", []),
                "conversation": result.get("conversation", ""),
                "proposedAllocations": result.get("proposedAllocations", [])
            },
            "messages": [
                {
                    "role": "assistant",
                    "content": response_content or "I'm ready to help with your project!"
                }
            ]
        }
    except Exception as e:
        print(f"Error in execute_agent: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/copilotkit")
async def copilotkit_endpoint(request: Dict[str, Any]):
    """Main CopilotKit endpoint for handling chat and actions"""
    try:
        # Extract messages from CopilotKit request
        messages = request.get("messages", [])
        thread_id = request.get("threadId", "default")

        # Convert to LangChain messages
        lc_messages = []
        for msg in messages:
            content = msg.get("content", "")
            role = msg.get("role", "user")

            if role == "user":
                lc_messages.append(HumanMessage(content=content))
            elif role == "assistant":
                lc_messages.append(AIMessage(content=content))

        # Prepare state
        state: NotebookAgentState = {
            "messages": lc_messages,
            "projectName": "AIGMV Notebook Project",
            "projectDescription": "Project management powered by LangChain DeepAgent",
            "users": [],
            "tasks": [],
            "conversation": "",
            "proposedAllocations": [],
        }

        # Run workflow with config including thread_id for checkpointer
        config = RunnableConfig(
            configurable={
                "thread_id": thread_id
            }
        )
        result = await workflow.ainvoke(state, config=config)

        # Extract response messages
        result_messages = result.get("messages", [])
        response_content = ""

        if result_messages:
            last_message = result_messages[-1]
            if hasattr(last_message, "content"):
                response_content = last_message.content

        # Return CopilotKit compatible response
        return {
            "messages": [
                {
                    "role": "assistant",
                    "content": response_content or "I'm ready to help with your project!"
                }
            ]
        }
    except Exception as e:
        print(f"Error in copilotkit endpoint: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/run")
async def run_agent(request: Dict[str, Any]):
    """AG-UI compatible endpoint for HttpAgent"""
    try:
        # HttpAgent sends AG-UI protocol messages
        # Extract messages from request
        messages = request.get("messages", [])
        state_updates = request.get("state", {})
        
        # Prepare state from request or use defaults
        state: NotebookAgentState = {
            "messages": [HumanMessage(content=msg.get("content", "")) for msg in messages if msg.get("role") == "user"],
            "projectName": state_updates.get("projectName", "AIGMV Notebook Project"),
            "projectDescription": state_updates.get("projectDescription", "Project management powered by LangChain DeepAgent"),
            "users": state_updates.get("users", []),
            "tasks": state_updates.get("tasks", []),
            "conversation": state_updates.get("conversation", ""),
            "proposedAllocations": state_updates.get("proposedAllocations", []),
        }
        
        # Run workflow
        result = await workflow.ainvoke(state)
        
        # Return AG-UI compatible response
        return {
            "messages": [
                {
                    "role": "assistant",
                    "content": f"Processed request. Project: {result.get('projectName')}, Tasks: {len(result.get('tasks', []))}"
                }
            ],
            "state": {
                "projectName": result.get("projectName"),
                "projectDescription": result.get("projectDescription"),
                "users": result.get("users", []),
                "tasks": result.get("tasks", []),
                "proposedAllocations": result.get("proposedAllocations", []),
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/agents/notebook_agent/invoke")
async def invoke_agent(request: Dict[str, Any]):
    """Invoke the agent with a request - compatible with LangGraphHttpAgent"""
    try:
        # Extract input from request
        input_data = request.get("input", {})
        config = request.get("config", {})
        
        # Prepare state
        state: NotebookAgentState = {
            "messages": [],
            "projectName": input_data.get("projectName", "AIGMV Notebook Project"),
            "projectDescription": input_data.get("projectDescription", "Project management powered by LangChain DeepAgent"),
            "users": input_data.get("users", []),
            "tasks": input_data.get("tasks", []),
            "conversation": input_data.get("conversation", ""),
            "proposedAllocations": [],
        }
        
        # If there's a message, add it
        if "message" in input_data:
            state["messages"] = [HumanMessage(content=input_data["message"])]
        
        # Run workflow
        result = await workflow.ainvoke(state, config=RunnableConfig(**config) if config else RunnableConfig())
        
        return {
            "output": {
                "projectName": result.get("projectName"),
                "projectDescription": result.get("projectDescription"),
                "users": result.get("users", []),
                "tasks": result.get("tasks", []),
                "proposedAllocations": result.get("proposedAllocations", []),
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/agents/notebook_agent/stream")
async def stream_agent(request: Dict[str, Any]):
    """Stream agent responses - compatible with LangGraphHttpAgent"""
    try:
        input_data = request.get("input", {})
        config = request.get("config", {})
        
        # Prepare state
        state: NotebookAgentState = {
            "messages": [],
            "projectName": input_data.get("projectName", "AIGMV Notebook Project"),
            "projectDescription": input_data.get("projectDescription", "Project management powered by LangChain DeepAgent"),
            "users": input_data.get("users", []),
            "tasks": input_data.get("tasks", []),
            "conversation": input_data.get("conversation", ""),
            "proposedAllocations": [],
        }
        
        # If there's a message, add it
        if "message" in input_data:
            state["messages"] = [HumanMessage(content=input_data["message"])]
        
        async def generate():
            async for chunk in workflow.astream(state, config=RunnableConfig(**config) if config else RunnableConfig()):
                yield f"data: {json.dumps(chunk)}\n\n"
            yield "data: [DONE]\n\n"
        
        return StreamingResponse(generate(), media_type="text/event-stream")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("DEEPAGENT_PORT", "8000"))
    uvicorn.run(app, host="0.0.0.0", port=port)

