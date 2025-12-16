"""
FastAPI server exposing LangGraph agent for CopilotKit integration
Uses LangGraphAGUIAgent pattern like with-langgraph-fastapi example
"""
import os
import warnings
import logging
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from src.agents.graph import create_workflow
from ag_ui_langgraph import LangGraphAgent, add_langgraph_fastapi_endpoint

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

_ = load_dotenv()
app = FastAPI(title="Notebook LangGraph API")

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
        description="Notebook agent for task allocation and project management.",
        graph=graph,
    )
    logger.info("Adding LangGraph endpoint...")
    add_langgraph_fastapi_endpoint(
        app=app,
        agent=agent,
        path="/",
    )
    logger.info("LangGraph endpoint added successfully")
except Exception as e:
    logger.error(f"Error setting up agent: {e}", exc_info=True)
    raise

# Health check endpoint
@app.get("/health")
async def health():
    return {"status": "healthy"}


@app.get("/")
async def root():
    return {"message": "Notebook LangGraph API", "status": "running"}


def main():
    """Run the uvicorn server."""
    port = int(os.getenv("LANGGRAPH_PORT", "8001"))
    try:
        uvicorn.run(
            "src.server:app",
            host="127.0.0.1",
            port=port,
            reload=False,  # Disable reload to prevent connection issues
            log_level="info",
            access_log=True,
        )
    except Exception as e:
        logger.error(f"Server failed to start: {e}", exc_info=True)
        raise


warnings.filterwarnings("ignore", category=UserWarning, module="pydantic")
if __name__ == "__main__":
    main()

