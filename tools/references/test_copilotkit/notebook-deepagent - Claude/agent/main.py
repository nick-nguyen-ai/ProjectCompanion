"""
FastAPI server exposing DeepAgent (multi-agent LangGraph) for CopilotKit integration.
Entry point for running the server.

Usage:
    python main.py
    # or
    uv run python main.py
"""
import os
import warnings
import logging
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from ag_ui_langgraph import LangGraphAgent, add_langgraph_fastapi_endpoint

from src.agents.graph import create_workflow

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

_ = load_dotenv()
app = FastAPI(title="Notebook DeepAgent API")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify allowed origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add exception handler to prevent server crashes
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler to prevent server crashes."""
    logger.error(f"Unhandled exception in request handler: {exc}", exc_info=True)
    import traceback
    logger.error(f"Traceback: {traceback.format_exc()}")
    from fastapi.responses import JSONResponse
    return JSONResponse(
        status_code=500,
        content={"error": str(exc), "type": type(exc).__name__, "status": "error"}
    )

# Add middleware to log all requests and catch errors
@app.middleware("http")
async def catch_exceptions_middleware(request, call_next):
    """Middleware to catch and log all exceptions."""
    try:
        response = await call_next(request)
        return response
    except Exception as e:
        logger.error(f"Exception in middleware: {e}", exc_info=True)
        import traceback
        logger.error(f"Traceback: {traceback.format_exc()}")
        from fastapi.responses import JSONResponse
        return JSONResponse(
            status_code=500,
            content={"error": str(e), "type": type(e).__name__}
        )

# Create the LangGraph workflow (multi-agent DeepAgent pattern)
try:
    logger.info("Creating DeepAgent LangGraph workflow...")
    graph = create_workflow()
    logger.info("DeepAgent workflow created successfully")
except Exception as e:
    logger.error(f"Failed to create workflow: {e}", exc_info=True)
    raise

# Create LangGraphAgent wrapper for CopilotKit
try:
    logger.info("Creating LangGraphAgent...")
    agent = LangGraphAgent(
        name="notebookDeepAgent",
        description="DeepAgent for task allocation and project management with supervisor routing to specialized sub-agents.",
        graph=graph,
    )
    logger.info("Adding LangGraph endpoint...")
    add_langgraph_fastapi_endpoint(
        app=app,
        agent=agent,
        path="/",
    )
    logger.info("LangGraph endpoint added successfully at /")
except Exception as e:
    logger.error(f"Error setting up agent: {e}", exc_info=True)
    raise

# Health check endpoint
@app.get("/health")
async def health():
    return {"status": "healthy", "agent_type": "deepagent"}


def main():
    """Run the uvicorn server."""
    port = int(os.getenv("PORT", "8000"))
    try:
        uvicorn.run(
            "main:app",
            host="127.0.0.1",
            port=port,
            reload=True,
            log_level="info",
            access_log=True,
        )
    except Exception as e:
        logger.error(f"Server failed to start: {e}", exc_info=True)
        raise


warnings.filterwarnings("ignore", category=UserWarning, module="pydantic")
if __name__ == "__main__":
    main()
