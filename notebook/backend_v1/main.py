"""
FastAPI server entry point
Uses src.server which implements CopilotKitSDK pattern
"""
import uvicorn
import os
from dotenv import load_dotenv

load_dotenv()

# Import app from src.server
from src.server import app

if __name__ == "__main__":
    port = int(os.getenv("PORT", "8123"))
    uvicorn.run(
        "main:app",
        host="127.0.0.1",
        port=port,
        reload=True,
        log_level="info",
        access_log=True,
    )

