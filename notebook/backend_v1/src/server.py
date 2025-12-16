"""
FastAPI server exposing LangGraph agent for CopilotKit integration
Uses CopilotKit SDK pattern like the official examples
Adapted for AIGMV Notebook with initial data loading
"""
import os
import logging
import json
import csv
from pathlib import Path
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

# Determine project root (two levels up from backend_v1)
BACKEND_DIR = Path(__file__).parent.parent
PROJECT_ROOT = BACKEND_DIR.parent.parent

app = FastAPI(
    title="AIGMV Notebook LangGraph API",
    description="Python LangGraph backend for AIGMV validation platform",
    version="0.1.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify allowed origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def load_initial_data():
    """Load initial data from CSV and JSON files"""
    team_members = []
    tasks = []
    
    # Load team members from context ledger
    ledger_path = PROJECT_ROOT / ".agent_core" / "context_ledger.json"
    if ledger_path.exists():
        try:
            with open(ledger_path, 'r', encoding='utf-8') as f:
                ledger = json.load(f)
            
            team_members_data = ledger.get("team_members", [])
            for idx, member in enumerate(team_members_data):
                team_members.append({
                    "id": idx,
                    "name": member.get("name", ""),
                    "role": member.get("role", ""),
                    "skills": member.get("skills", []),
                    "email": member.get("email", ""),
                })
            logger.info(f"Loaded {len(team_members)} team members from context ledger")
        except Exception as e:
            logger.error(f"Error loading context ledger: {e}", exc_info=True)
    else:
        logger.warning(f"Context ledger not found at {ledger_path}")
        # Fallback to default team members
        team_members = [
            {"id": 0, "name": "Louis", "role": "manager", "skills": ["project_management", "reporting"], "email": "louis@validation-team.com"},
            {"id": 1, "name": "Nick", "role": "validator", "skills": ["llm_evaluation", "rag_testing"], "email": "nick@validation-team.com"},
            {"id": 2, "name": "Emily", "role": "engineer", "skills": ["code_review", "performance_testing"], "email": "emily@validation-team.com"},
        ]
    
    # Load tasks from CSV
    csv_path = PROJECT_ROOT / "data_ingest" / "Master_Schedule.csv"
    if csv_path.exists():
        try:
            with open(csv_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    # Map CSV status to our format
                    status = row.get("Status", "pending").lower().replace(" ", "_")
                    if status == "completed":
                        status = "completed"
                    elif "in_progress" in status or "in progress" in status:
                        status = "in_progress"
                    else:
                        status = "pending"
                    
                    task = {
                        "Task_ID": row.get("Task_ID", ""),
                        "Task_Name": row.get("Task_Name", ""),
                        "Owner": row.get("Owner", ""),
                        "Role": row.get("Role", ""),
                        "Category": row.get("Category", "Planning"),
                        "Priority": row.get("Priority", "Medium"),
                        "Status": status,
                        "Start_Date": row.get("Start_Date", ""),
                        "Target_Date": row.get("Target_Date", ""),
                        "Completed_Date": row.get("Completed_Date", ""),
                        "Progress_Percent": int(row.get("Progress_Percent", 0)) if row.get("Progress_Percent") else 0,
                        "Estimated_Hours": float(row.get("Estimated_Hours", 0)) if row.get("Estimated_Hours") else None,
                        "Actual_Hours": float(row.get("Actual_Hours", 0)) if row.get("Actual_Hours") else None,
                        "Dependencies": row.get("Dependencies", ""),
                        "Notes": row.get("Notes", ""),
                        "Description": row.get("Notes", ""),  # Use Notes as Description
                    }
                    tasks.append(task)
            
            logger.info(f"Loaded {len(tasks)} tasks from Master_Schedule.csv")
        except Exception as e:
            logger.error(f"Error loading tasks CSV: {e}", exc_info=True)
            tasks = []
    else:
        logger.warning(f"Master_Schedule.csv not found at {csv_path}")
        tasks = []
    
    return team_members, tasks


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
        name="taskAgent",
        description="Task management agent for AIGMV Notebook. Handles task creation, assignment, and status updates for the ChatEval Validation Project.",
        graph=graph,
    )
    logger.info("LangGraphAgent created successfully")
except Exception as e:
    logger.error(f"Failed to create agent: {e}", exc_info=True)
    raise

# Add LangGraph FastAPI endpoint (exposes LangGraph native API)
try:
    logger.info("Adding LangGraph FastAPI endpoint...")
    add_langgraph_fastapi_endpoint(
        app=app,
        agent=agent,
        path="/",  # Expose at root to match LangGraphHttpAgent expectations
    )
    logger.info("LangGraph endpoint added successfully at /")
except Exception as e:
    logger.error(f"Failed to add endpoint: {e}", exc_info=True)
    raise

# Health check endpoint
@app.get("/health")
async def health():
    return {"status": "healthy", "agent": "taskAgent"}


@app.get("/")
async def root():
    return {"message": "AIGMV Notebook LangGraph API", "status": "running", "agent": "taskAgent"}


# Load initial data
initial_team_members, initial_tasks = load_initial_data()
logger.info(f"Initial data loaded: {len(initial_team_members)} team members, {len(initial_tasks)} tasks")


if __name__ == "__main__":
    port = int(os.getenv("PORT", "8123"))
    uvicorn.run(app, host="127.0.0.1", port=port, reload=True, log_level="info", access_log=True)

