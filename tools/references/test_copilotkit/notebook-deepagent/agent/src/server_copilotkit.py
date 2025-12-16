"""
Server using CopilotKit SDK for proper agent integration
Based on the customer support example
"""
import os
from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI
import uvicorn
from copilotkit.integrations.fastapi import add_fastapi_endpoint
from copilotkit import CopilotKitSDK, LangGraphAgent
from .agents.graph import create_workflow

app = FastAPI(title="Notebook DeepAgent API")

# Create the workflow
workflow = create_workflow()

# Create CopilotKit SDK with the agent
sdk = CopilotKitSDK(
    agents=[
        LangGraphAgent(
            name="notebookAgent",
            description="Notebook project management agent powered by LangChain DeepAgent",
            graph=workflow,
        ),
    ],
)

# Add CopilotKit endpoint
add_fastapi_endpoint(app, sdk, "/copilotkit")


@app.get("/")
async def root():
    return {"message": "Notebook DeepAgent API", "status": "running"}


@app.get("/health")
async def health():
    return {"status": "healthy"}


def main():
    """Run the uvicorn server."""
    port = int(os.getenv("DEEPAGENT_PORT", "8000"))
    uvicorn.run("src.server_copilotkit:app", host="0.0.0.0", port=port, reload=True)


if __name__ == "__main__":
    main()
