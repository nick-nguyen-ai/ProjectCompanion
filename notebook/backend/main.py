"""
Main entry point for AIGMV Notebook Backend
Run with: uv run python main.py
"""
from src.server import app
import uvicorn
import os
from dotenv import load_dotenv

load_dotenv()

if __name__ == "__main__":
    port = int(os.getenv("PORT", 8123))
    uvicorn.run(
        "src.server:app",
        host="127.0.0.1",
        port=port,
        reload=True,
        log_level=os.getenv("LOG_LEVEL", "info")
    )

