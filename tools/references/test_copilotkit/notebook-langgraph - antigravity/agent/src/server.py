"""
FastAPI server exposing LangGraph agent for CopilotKit integration
Uses CopilotKit SDK pattern like the official examples
"""
import os
import logging
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from copilotkit.integrations.fastapi import add_fastapi_endpoint
from copilotkit import CopilotKitSDK, LangGraphAgent
from .agents.graph import create_workflow

load_dotenv()

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Notebook LangGraph API")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify allowed origins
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

# Create CopilotKit SDK with LangGraphAgent
try:
    logger.info("Creating CopilotKit SDK...")
    sdk = CopilotKitSDK(
        agents=[
            LangGraphAgent(
                name="notebookAgent",
                description="Notebook agent for task allocation and project management.",
                graph=graph,
            ),
        ],
    )
    logger.info("CopilotKit SDK created successfully")
except Exception as e:
    logger.error(f"Failed to create SDK: {e}", exc_info=True)
    raise

# Add CopilotKit endpoint
try:
    logger.info("Adding CopilotKit endpoint...")
    add_fastapi_endpoint(app, sdk, "/copilotkit")
    logger.info("CopilotKit endpoint added successfully at /copilotkit")
except Exception as e:
    logger.error(f"Failed to add endpoint: {e}", exc_info=True)
    raise

# Health check endpoint
@app.get("/health")
async def health():
    return {"status": "healthy"}


@app.get("/")
async def root():
    return {"message": "Notebook LangGraph API", "status": "running"}


if __name__ == "__main__":
    port = int(os.getenv("LANGGRAPH_PORT", "8002"))
    uvicorn.run(app, host="0.0.0.0", port=port)

