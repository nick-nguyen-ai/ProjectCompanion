"""
FastAPI server exposing LangGraph agent for CopilotKit integration
Uses CopilotKit SDK pattern with LangGraphAgent
"""
import os
import logging
import json
import csv
from pathlib import Path
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from copilotkit.integrations.fastapi import add_fastapi_endpoint
from copilotkit import CopilotKitSDK, LangGraphAgent
from .agent.graph import create_workflow
from .agent.state import NotebookAgentState

load_dotenv()

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Project root is 2 levels up from backend folder
# notebook/backend/ → notebook/ → ProjectCompanion/
BACKEND_DIR = Path(__file__).parent.parent
PROJECT_ROOT = BACKEND_DIR.parent.parent

app = FastAPI(
    title="AIGMV Notebook Backend API",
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


def load_initial_data() -> dict:
    """
    Load initial data from CSV and JSON files.
    Returns a dict with tasks and team members for reference.
    Note: Actual state is managed by LangGraph, this is just for logging/reference.
    """
    data = {
        "project_name": "ChatEval Validation Project",
        "project_description": "",
        "team_members": [],
        "tasks": []
    }
    
    # Load team members from context_ledger.json
    ledger_path = PROJECT_ROOT / ".agent_core" / "context_ledger.json"
    if ledger_path.exists():
        try:
            with open(ledger_path, 'r', encoding='utf-8') as f:
                ledger = json.load(f)
                
            # Set project name and description
            project_metadata = ledger.get("project_metadata", {})
            data["project_name"] = project_metadata.get("name", "ChatEval Validation Project")
            data["project_description"] = project_metadata.get("description", "")
            
            # Load team members
            team_members = ledger.get("team_members", [])
            data["team_members"] = team_members
            logger.info(f"Loaded {len(team_members)} team members from context ledger")
        except Exception as e:
            logger.error(f"Error loading context ledger: {e}", exc_info=True)
    else:
        logger.warning(f"Context ledger not found at {ledger_path}")
        # Default team members if ledger not found
        data["team_members"] = [
            {
                "name": "Louis",
                "role": "manager",
                "skills": ["project_management", "reporting", "policy_interpretation"],
                "email": "louis@validation-team.com"
            },
            {
                "name": "Nick",
                "role": "validator",
                "skills": ["llm_evaluation", "rag_testing", "safety_validation"],
                "email": "nick@validation-team.com"
            },
            {
                "name": "Emily",
                "role": "engineer",
                "skills": ["code_review", "performance_testing", "ml_engineering"],
                "email": "emily@validation-team.com"
            }
        ]
    
    # Load tasks from Master_Schedule.csv
    csv_path = PROJECT_ROOT / "data_ingest" / "Master_Schedule.csv"
    if csv_path.exists():
        try:
            tasks = []
            with open(csv_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    # Convert CSV row to task dict
                    task = {
                        "Task_ID": row.get("Task_ID", ""),
                        "Task_Name": row.get("Task_Name", ""),
                        "Owner": row.get("Owner", ""),
                        "Role": row.get("Role", ""),
                        "Category": row.get("Category", "Planning"),
                        "Priority": row.get("Priority", "Medium"),
                        "Status": row.get("Status", "pending").lower().replace(" ", "_"),
                        "Start_Date": row.get("Start_Date", ""),
                        "Target_Date": row.get("Target_Date", ""),
                        "Completed_Date": row.get("Completed_Date", ""),
                        "Progress_Percent": int(row.get("Progress_Percent", 0)) if row.get("Progress_Percent") else 0,
                        "Estimated_Hours": float(row.get("Estimated_Hours", 0)) if row.get("Estimated_Hours") else None,
                        "Actual_Hours": float(row.get("Actual_Hours", 0)) if row.get("Actual_Hours") else None,
                        "Dependencies": row.get("Dependencies", ""),
                        "Notes": row.get("Notes", ""),
                    }
                    tasks.append(task)
            
            data["tasks"] = tasks
            logger.info(f"Loaded {len(tasks)} tasks from Master_Schedule.csv")
        except Exception as e:
            logger.error(f"Error loading tasks CSV: {e}", exc_info=True)
            data["tasks"] = []
    else:
        logger.warning(f"Master_Schedule.csv not found at {csv_path}")
        data["tasks"] = []
    
    return data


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
                name="taskAgent",
                description="Task management agent for AIGMV Notebook. Handles task creation, assignment, and status updates for the ChatEval Validation Project.",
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
    """Health check endpoint"""
    return {"status": "healthy", "agent": "taskAgent"}


@app.get("/")
async def root():
    """Root endpoint"""
    return {"message": "AIGMV Notebook Backend API", "status": "running", "agent": "taskAgent"}


# Load initial data for reference (actual state is managed by LangGraph)
initial_data = load_initial_data()
logger.info(f"Initial data loaded: {len(initial_data['tasks'])} tasks, {len(initial_data['team_members'])} team members")

