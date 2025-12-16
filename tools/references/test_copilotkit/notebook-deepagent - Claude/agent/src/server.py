"""
FastAPI server exposing LangGraph agent for CopilotKit integration
Uses ag_ui_langgraph pattern (compatible with notebook-langgraph)
"""
import os
import logging
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from ag_ui_langgraph import LangGraphAgent, add_langgraph_fastapi_endpoint
from .agents.graph import create_workflow

load_dotenv()

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Notebook DeepAgent API")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create the LangGraph workflow
try:
    logger.info("Creating LangGraph workflow...")
    graph = create_workflow()
    logger.info("LangGraph workflow created successfully")
except Exception as e:
    logger.error(f"Failed to create workflow: {e}", exc_info=True)
    raise

# Create LangGraphAgent
try:
    logger.info("Creating LangGraphAgent...")
    agent = LangGraphAgent(
        name="notebookAgent",
        graph=graph,
    )
    logger.info("LangGraphAgent created successfully")
except Exception as e:
    logger.error(f"Failed to create agent: {e}", exc_info=True)
    raise

# Add CopilotKit endpoint
try:
    logger.info("Adding CopilotKit endpoint...")
    # Mount at /copilotkit to match frontend configuration
    add_langgraph_fastapi_endpoint(app, agent, path="/copilotkit")
    logger.info("CopilotKit endpoint added successfully at /copilotkit")
except Exception as e:
    logger.error(f"Failed to add endpoint: {e}", exc_info=True)
    raise

# Health check endpoint (optional, add_langgraph_fastapi_endpoint adds one too)
@app.get("/health")
async def health():
    return {"status": "healthy"}

@app.get("/")
async def root():
    return {"message": "Notebook DeepAgent API", "status": "running"}

if __name__ == "__main__":
    port = int(os.getenv("DEEPAGENT_PORT", "8002"))
    uvicorn.run(app, host="0.0.0.0", port=port)
